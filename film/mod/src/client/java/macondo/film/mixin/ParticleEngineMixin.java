package macondo.film.mixin;

import macondo.film.Film;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleEngine;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ParticleEngine.class)
public class ParticleEngineMixin {
	@Inject(method = "createParticle", at = @At("HEAD"), cancellable = true)
	private void film$none(ParticleOptions o, double x, double y, double z, double a, double b, double c, CallbackInfoReturnable<Particle> ci) { if (Film.gone(x, z) || Film.before(x, y, z) || Film.on() && o.getType() == ParticleTypes.SPORE_BLOSSOM_AIR) ci.setReturnValue(null); }
}
