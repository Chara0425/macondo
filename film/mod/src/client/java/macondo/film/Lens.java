package macondo.film;

import com.mojang.blaze3d.opengl.GlTexture;
import com.mojang.blaze3d.pipeline.RenderTarget;
import java.io.IOException;
import java.io.OutputStream;
import java.io.UncheckedIOException;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.stream.IntStream;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL15;
import org.lwjgl.opengl.GL21;
import org.lwjgl.opengl.GL30;
import org.lwjgl.system.MemoryUtil;

/** Fetches the drawn pictures from the graphics card, lays the parts of an exposure over each other in linear light and sends the result: 3 bytes a pixel, top line first. */
final class Lens {
	private static final int RING = 3; private static final int[] LIGHT = new int[256]; private static final byte[] CODE = new byte[65536];
	static {
		for (int i = 0; i < 256; i++) { double v = i / 255.; LIGHT[i] = (int) Math.round(65535 * (v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4))); }
		for (int i = 0; i < 65536; i++) { double v = i / 65535.; CODE[i] = (byte) Math.round(255 * (v <= .0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - .055)); }
	}

	private final int w, h, parts; private final int[] pbo = new int[RING]; private final int fbo; private long asked, read; private final int[] sum; private final ArrayBlockingQueue<byte[]> out = new ArrayBlockingQueue<>(4), free = new ArrayBlockingQueue<>(8); private final Thread sender;

	Lens(int w, int h, int parts, OutputStream to) {
		this.w = w; this.h = h; this.parts = parts; sum = parts > 1 ? new int[w * h * 3] : null; fbo = GL30.glGenFramebuffers(); GL15.glGenBuffers(pbo); int was = GL11.glGetInteger(GL21.GL_PIXEL_PACK_BUFFER_BINDING);
		for (int b : pbo) { GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER, b); GL15.glBufferData(GL21.GL_PIXEL_PACK_BUFFER, 4L * w * h, GL15.GL_STREAM_READ); } GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER, was);
		for (int i = 0; i < 6; i++) free.add(new byte[w * h * 3]);
		sender = new Thread(() -> { try { for (byte[] b; (b = out.take()).length > 0; free.add(b)) to.write(b); to.flush(); } catch (IOException e) { throw new UncheckedIOException(e); } catch (InterruptedException e) { throw new IllegalStateException(e); } }, "film"); sender.start();
	}

	void take(RenderTarget t) {
		if (asked - read == RING) develop();
		int r = GL11.glGetInteger(GL30.GL_READ_FRAMEBUFFER_BINDING), p = GL11.glGetInteger(GL21.GL_PIXEL_PACK_BUFFER_BINDING);
		GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, fbo); GL30.glFramebufferTexture2D(GL30.GL_READ_FRAMEBUFFER, GL30.GL_COLOR_ATTACHMENT0, GL11.GL_TEXTURE_2D, ((GlTexture) t.getColorTexture()).glId(), 0);
		GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER, pbo[(int) (asked++ % RING)]); GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT, 4); GL11.glPixelStorei(GL11.GL_PACK_ROW_LENGTH, 0); GL11.glReadPixels(0, 0, w, h, GL11.GL_RGBA, GL11.GL_UNSIGNED_BYTE, 0L);
		GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, r); GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER, p);
	}

	private void develop() {
		int p = GL11.glGetInteger(GL21.GL_PIXEL_PACK_BUFFER_BINDING), part = (int) (read % parts); GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER, pbo[(int) (read++ % RING)]); long m = GL15.nglMapBuffer(GL21.GL_PIXEL_PACK_BUFFER, GL15.GL_READ_ONLY);
		byte[] b; try { b = part == parts - 1 ? free.take() : null; } catch (InterruptedException e) { throw new IllegalStateException(e); }
		IntStream.range(0, h).parallel().forEach(y -> {
			long s = m + 4L * w * (h - 1 - y); int o = y * w * 3;
			for (int x = 0; x < w; x++, s += 4, o += 3) {
				int c = MemoryUtil.memGetInt(s); if (parts == 1) { b[o] = (byte) c; b[o + 1] = (byte) (c >> 8); b[o + 2] = (byte) (c >> 16); continue; }
				int red = LIGHT[c & 255], green = LIGHT[c >> 8 & 255], blue = LIGHT[c >> 16 & 255]; if (part > 0) { red += sum[o]; green += sum[o + 1]; blue += sum[o + 2]; }
				if (b == null) { sum[o] = red; sum[o + 1] = green; sum[o + 2] = blue; } else { b[o] = CODE[red / parts]; b[o + 1] = CODE[green / parts]; b[o + 2] = CODE[blue / parts]; }
			}
		});
		GL15.glUnmapBuffer(GL21.GL_PIXEL_PACK_BUFFER); GL15.glBindBuffer(GL21.GL_PIXEL_PACK_BUFFER, p); if (b != null) try { out.put(b); } catch (InterruptedException e) { throw new IllegalStateException(e); }
	}

	void close() {
		while (read < asked) develop();
		try { out.put(new byte[0]); sender.join(); } catch (InterruptedException e) { throw new IllegalStateException(e); }
		GL15.glDeleteBuffers(pbo); GL30.glDeleteFramebuffers(fbo);
	}
}
