package macondo.thing.mixin;

import net.minecraft.core.NonNullList;
import net.minecraft.core.RegistryAccess;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.AbstractCookingRecipe;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.SingleRecipeInput;
import net.minecraft.world.level.block.entity.AbstractFurnaceBlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Lets a recipe give more than one of its result every time (eight nuggets for a gold fish), not only the first time. */
@Mixin(AbstractFurnaceBlockEntity.class)
public class FurnaceMixin {
	@Redirect(method = "burn", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/item/ItemStack;grow(I)V"))
	private static void macondo$all(ItemStack out, int one, RegistryAccess a, RecipeHolder<? extends AbstractCookingRecipe> r, SingleRecipeInput in, NonNullList<ItemStack> l, int most) { out.grow(r.value().assemble(in, a).getCount()); }

	@Inject(method = "canBurn", at = @At("RETURN"), cancellable = true)
	private static void macondo$room(RegistryAccess a, RecipeHolder<? extends AbstractCookingRecipe> r, SingleRecipeInput in, NonNullList<ItemStack> l, int most, CallbackInfoReturnable<Boolean> ci) {
		if (!ci.getReturnValue() || l.get(2).isEmpty()) return; int n = r.value().assemble(in, a).getCount(); if (n > 1 && l.get(2).getCount() + n > l.get(2).getMaxStackSize()) ci.setReturnValue(false);
	}
}
