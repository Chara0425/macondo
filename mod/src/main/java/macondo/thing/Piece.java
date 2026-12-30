package macondo.thing;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Arrays;
import java.util.stream.IntStream;
import org.joml.Matrix4f;

/** One model standing somewhere: name in models.bin, twelve numbers (a 3x4 matrix by rows, relative to the block's corner), light of its own 0-15. */
public record Piece(String model, float[] at, int light) {
	private static final Codec<float[]> FLOATS = Codec.INT_STREAM.xmap(s -> { int[] a = s.toArray(); float[] f = new float[12]; for (int i = 0; i < 12; i++) f[i] = Float.intBitsToFloat(a[i]); return f; },
		f -> IntStream.range(0, 12).map(i -> Float.floatToRawIntBits(f[i])));
	public static final Codec<Piece> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.STRING.fieldOf("m").forGetter(Piece::model), FLOATS.fieldOf("t").forGetter(Piece::at), Codec.INT.optionalFieldOf("l", 0).forGetter(Piece::light)).apply(i, Piece::new));

	@Override public boolean equals(Object o) { return o instanceof Piece p && light == p.light && model.equals(p.model) && Arrays.equals(at, p.at); }
	@Override public int hashCode() { return model.hashCode() * 31 + Arrays.hashCode(at); }

	public Matrix4f matrix() { return new Matrix4f(at[0], at[4], at[8], 0, at[1], at[5], at[9], 0, at[2], at[6], at[10], 0, at[3], at[7], at[11], 1); }

	/** The piece seen from another corner after m has moved everything. */
	public Piece moved(Matrix4f m) {
		Matrix4f r = new Matrix4f(m).mul(matrix());
		return new Piece(model, new float[] {r.m00(), r.m10(), r.m20(), r.m30(), r.m01(), r.m11(), r.m21(), r.m31(), r.m02(), r.m12(), r.m22(), r.m32()}, light);
	}
}
