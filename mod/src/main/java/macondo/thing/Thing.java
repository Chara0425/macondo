package macondo.thing;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.phys.AABB;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** One object: a chair, a cup, a wall of pictures. kind: its entry in the catalogue ("" if it has none); box: what one can point at, relative to the block; parts: boxes (six numbers each) that follow the shape closer, may be empty;
 * yaw: box and parts are meant turned by so many degrees round the middle of the box, clockwise from above (the pieces are turned already); click: what happens on use; words: what the letters on it mean, in Chinese (the town writes Spanish). */
public record Thing(String kind, List<Piece> pieces, List<Float> box, List<Float> parts, float yaw, String click, int flags, String words) {
	/** Stands under a roof: not drawn from far away. */
	public static final int INDOORS = 1;
	/** A big model held by several blocks, each drawing only what lies in its own 16-block section. */
	public static final int SHARED = 2;
	/** One can stand on it and not walk through. */
	public static final int HARD = 4;
	/** Part of the scenery: cannot be picked up by itself. */
	public static final int FIXED = 8;
	/** Too thin or open to be hit piece by piece: pointed at by its outer box, its parts only stop a walker. */
	public static final int LOOSE = 16;

	public static final Codec<Thing> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.STRING.optionalFieldOf("k", "").forGetter(Thing::kind), Piece.CODEC.listOf().fieldOf("p").forGetter(Thing::pieces),
		Codec.FLOAT.listOf(6, 6).fieldOf("b").forGetter(Thing::box), Codec.FLOAT.listOf().optionalFieldOf("h", List.of()).forGetter(Thing::parts), Codec.FLOAT.optionalFieldOf("y", 0F).forGetter(Thing::yaw),
		Codec.STRING.optionalFieldOf("c", "").forGetter(Thing::click), Codec.INT.optionalFieldOf("f", 0).forGetter(Thing::flags), Codec.STRING.optionalFieldOf("z", "").forGetter(Thing::words)).apply(i, Thing::new));

	public Thing(String kind, List<Piece> pieces, List<Float> box, String click, int flags) { this(kind, pieces, box, List.of(), 0, click, flags, ""); }

	public boolean is(int flag) { return (flags & flag) != 0; }

	/** May take up other cells beside its own: whatever can be picked up, and boxes that answer. */
	boolean wide() { return !is(FIXED) || pieces.isEmpty(); }

	/** The straight box around it. */
	public AABB bounds() { return new Body(this).bounds; }

	/** After a turn about the upright axis and a shift. */
	public Thing moved(Matrix4f m) {
		List<Piece> l = new ArrayList<>(pieces.size()); for (Piece p : pieces) l.add(p.moved(m));
		Vector3f c = new Vector3f((box.get(0) + box.get(3)) / 2, 0, (box.get(2) + box.get(5)) / 2), d = m.transformPosition(new Vector3f(c)).sub(c); float y = (yaw - (float) Math.toDegrees(Math.atan2(m.m20(), m.m22()))) % 360; if (y < -.01F) y += 360;
		return new Thing(kind, List.copyOf(l), shifted(box, d), shifted(parts, d), y, click, flags, words);
	}

	private static List<Float> shifted(List<Float> l, Vector3f d) { Float[] r = new Float[l.size()]; for (int i = 0; i < r.length; i++) r[i] = l.get(i) + (i % 3 == 0 ? d.x : i % 3 == 1 ? d.y : d.z); return List.of(r); }

	public Thing with(String kind, int flags) { return new Thing(kind, pieces, box, parts, yaw, click, flags, words); }
}
