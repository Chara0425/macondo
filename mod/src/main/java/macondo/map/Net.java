package macondo.map;

import macondo.Macondo;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** What server and player tell each other about the town. */
public final class Net {
	/** The map's file (gzip), sent on joining a world that has one. */
	public record Town(byte[] file) implements CustomPacketPayload {
		public static final Type<Town> TYPE = new Type<>(Macondo.id("town"));
		static final StreamCodec<RegistryFriendlyByteBuf, Town> CODEC = StreamCodec.composite(ByteBufCodecs.byteArray(1 << 20), Town::file, Town::new);
		@Override public Type<Town> type() { return TYPE; }
	}

	/** still: the sun stands; end: ticks since the last page was begun, 0 = not reading. */
	public record State(boolean still, boolean flies, int fish, int end) implements CustomPacketPayload {
		public static final Type<State> TYPE = new Type<>(Macondo.id("state"));
		static final StreamCodec<RegistryFriendlyByteBuf, State> CODEC = StreamCodec.composite(ByteBufCodecs.BOOL, State::still, ByteBufCodecs.BOOL, State::flies, ByteBufCodecs.VAR_INT, State::fish, ByteBufCodecs.VAR_INT, State::end, State::new);
		@Override public Type<State> type() { return TYPE; }
	}

	/** A line of the parchment was touched: the number of a place, or one of the switches. */
	public record Ask(int what) implements CustomPacketPayload {
		public static final int SUN = 1000, FLY = 1001;
		public static final Type<Ask> TYPE = new Type<>(Macondo.id("ask"));
		static final StreamCodec<RegistryFriendlyByteBuf, Ask> CODEC = StreamCodec.composite(ByteBufCodecs.VAR_INT, Ask::what, Ask::new);
		@Override public Type<Ask> type() { return TYPE; }
	}

	static void init() { PayloadTypeRegistry.playS2C().register(Town.TYPE, Town.CODEC); PayloadTypeRegistry.playS2C().register(State.TYPE, State.CODEC); PayloadTypeRegistry.playC2S().register(Ask.TYPE, Ask.CODEC); }

	private Net() {}
}
