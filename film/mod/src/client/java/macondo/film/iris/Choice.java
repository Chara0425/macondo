package macondo.film.iris;

import java.util.List;
import java.util.Set;
import net.fabricmc.loader.api.FabricLoader;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/** Only for a camera that films with Iris and Sodium instead of OptiFine. The town itself is put into Sodium's terrain by the launcher mod. */
public class Choice implements IMixinConfigPlugin {
	private static final boolean HERE = FabricLoader.getInstance().isModLoaded("iris");
	@Override public boolean shouldApplyMixin(String target, String mixin) { return HERE; }
	@Override public void onLoad(String p) {}
	@Override public String getRefMapperConfig() { return null; }
	@Override public void acceptTargets(Set<String> mine, Set<String> others) {}
	@Override public List<String> getMixins() { return null; }
	@Override public void preApply(String target, ClassNode n, String mixin, IMixinInfo i) {}
	@Override public void postApply(String target, ClassNode n, String mixin, IMixinInfo i) {}
}
