package macondo.thing;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.AbstractCookingRecipe;
import net.minecraft.world.item.crafting.CookingBookCategory;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.item.crafting.SingleItemRecipe;
import net.minecraft.world.item.crafting.SmeltingRecipe;

/** The colonel's circle: a gold fish goes into the furnace and all eight grains come out. The game's own furnace recipes give one of a thing. */
public class MeltingRecipe extends SmeltingRecipe {
	public static final RecipeSerializer<SmeltingRecipe> SERIALIZER = new RecipeSerializer<>() {
		private static final MapCodec<SmeltingRecipe> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(Codec.STRING.optionalFieldOf("group", "").forGetter(SingleItemRecipe::group), CookingBookCategory.CODEC.fieldOf("category").orElse(CookingBookCategory.MISC).forGetter(AbstractCookingRecipe::category),
			Ingredient.CODEC.fieldOf("ingredient").forGetter(SingleItemRecipe::input), ItemStack.STRICT_CODEC.fieldOf("result").forGetter(r -> ((MeltingRecipe) r).result()), Codec.FLOAT.fieldOf("experience").orElse(0F).forGetter(AbstractCookingRecipe::experience), Codec.INT.fieldOf("cookingtime").orElse(200).forGetter(AbstractCookingRecipe::cookingTime)).apply(i, MeltingRecipe::new));
		private static final StreamCodec<RegistryFriendlyByteBuf, SmeltingRecipe> STREAM = new AbstractCookingRecipe.Serializer<SmeltingRecipe>(MeltingRecipe::new, 200).streamCodec();
		@Override public MapCodec<SmeltingRecipe> codec() { return CODEC; }
		@Override public StreamCodec<RegistryFriendlyByteBuf, SmeltingRecipe> streamCodec() { return STREAM; }
	};

	public MeltingRecipe(String group, CookingBookCategory category, Ingredient in, ItemStack out, float experience, int time) { super(group, category, in, out, experience, time); }

	@Override public ItemStack result() { return super.result(); }
	@Override public RecipeSerializer<SmeltingRecipe> getSerializer() { return SERIALIZER; }
}
