package macondo.people;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.util.StringRepresentable;

/** How a person looks. who: the id in the cast; skin: sprite entity/people/skin; hat, hand: shapes of models.bin (hat "#rrggbb": a rain hood; hand "aim": both arms raised); cape: sprite entity/people/cape; coat: "rrggbb", oilskin over everything. name, says: another name than that of the cast and the keys of the lines in voices.json, with commas ("": those of who). */
public record Look(String who, String skin, boolean slim, float scale, Stance stance, String hat, String hand, String cape, String coat, String name, String says) {
	public enum Stance implements StringRepresentable {
		STANDING, SITTING, CROUCHING, LYING, SWIMMING;
		public static final Codec<Stance> CODEC = StringRepresentable.fromEnum(Stance::values);
		@Override public String getSerializedName() { return name().toLowerCase(); }
	}

	public static final MapCodec<Look> MAP = RecordCodecBuilder.mapCodec(i -> i.group(Codec.STRING.fieldOf("who").forGetter(Look::who), Codec.STRING.fieldOf("skin").forGetter(Look::skin), Codec.BOOL.optionalFieldOf("slim", false).forGetter(Look::slim),
		Codec.FLOAT.optionalFieldOf("scale", 1F).forGetter(Look::scale), Stance.CODEC.optionalFieldOf("stance", Stance.STANDING).forGetter(Look::stance), Codec.STRING.optionalFieldOf("hat", "").forGetter(Look::hat), Codec.STRING.optionalFieldOf("hand", "").forGetter(Look::hand),
		Codec.STRING.optionalFieldOf("cape", "").forGetter(Look::cape), Codec.STRING.optionalFieldOf("coat", "").forGetter(Look::coat), Codec.STRING.optionalFieldOf("name", "").forGetter(Look::name), Codec.STRING.optionalFieldOf("says", "").forGetter(Look::says)).apply(i, Look::new));
	public static final Codec<Look> CODEC = MAP.codec();
	public static final Look NOBODY = new Look("townsman_b", "townsman_b", false, 1, Stance.STANDING, "", "", "", "", "", "");

	public Look in(Stance s) { return new Look(who, skin, slim, scale, s, hat, hand, cape, coat, name, says); }
	public Look named(String n) { return new Look(who, skin, slim, scale, stance, hat, hand, cape, coat, n, says); }
	public String called() { return name.isEmpty() ? Cast.name(who) : name; }
}
