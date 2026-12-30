package macondo.client;

import java.util.List;
import java.util.Set;
import net.fabricmc.loader.api.FabricLoader;
import org.objectweb.asm.tree.ClassNode;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

/** Fabric's own renderer steps back when another one (OptiFine) says it is there: IndigoMixin is for the one case, SubmitNodeCollectionMixin for the other. */
public class Choice implements IMixinConfigPlugin {
	private static final boolean OTHER = FabricLoader.getInstance().getAllMods().stream().anyMatch(m -> m.getMetadata().containsCustomValue("fabric-renderer-api-v1:contains_renderer"));

	@Override public boolean shouldApplyMixin(String target, String mixin) { return mixin.endsWith(".IndigoMixin") ? !OTHER : !mixin.endsWith(".SubmitNodeCollectionMixin") || OTHER; }
	@Override public void onLoad(String p) {}
	@Override public String getRefMapperConfig() { return null; }
	@Override public void acceptTargets(Set<String> mine, Set<String> others) {}
	@Override public List<String> getMixins() { return null; }
	@Override public void preApply(String target, ClassNode n, String mixin, IMixinInfo i) {}
	@Override public void postApply(String target, ClassNode n, String mixin, IMixinInfo i) {}
}
