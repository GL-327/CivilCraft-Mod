package com.civilcraft.fishing;

import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemData;
import com.civilcraft.items.Tooltips;
import com.civilcraft.core.text.Txt;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.jspecify.annotations.Nullable;

/** A caught fish as an item: the species is the item and its length and mass ride in the stack's extra data. */
public final class FishStack {
	private static final String CM = "cm";
	private static final String GRAMS = "g";
	private static final String SHARE = "f";

	private FishStack() {
	}

	/** Puts the tooltip lines on. Called once at start. */
	public static void init() {
		Tooltips.addSection(Tooltips.LORE - 1, (stack, item, viewer, out) -> {
			Sizing.Size size = sizeOf(stack);
			if (size != null) {
				out.add(Txt.of("&7Length: &f" + Sizing.length(size.cm())));
				out.add(Txt.of("&7Mass: &f" + Sizing.mass(size.grams())));
				if (size.trophy()) {
					out.add(Txt.of("&6Trophy size"));
				}
			}
		});
	}

	/** One of this species at this size. The four vanilla fish stay plain items: their size is recorded and shown but not carried. */
	public static ItemStack of(Fish fish, Sizing.Size size) {
		if (!fish.custom()) {
			return new ItemStack(fish.vanilla.endsWith("cod") ? Items.COD : fish.vanilla.endsWith("salmon") ? Items.SALMON : fish.vanilla.endsWith("pufferfish") ? Items.PUFFERFISH : Items.TROPICAL_FISH);
		}
		ItemStack stack = CustomItems.resolve(fish.id, 1);
		ItemData.editExtra(stack, extra -> {
			extra.putInt(CM, size.cm());
			extra.putInt(GRAMS, size.grams());
			extra.putInt(SHARE, (int) Math.round(size.fraction() * 1000));
		});
		return stack;
	}

	public static Sizing.@Nullable Size sizeOf(ItemStack stack) {
		Fish fish = speciesOf(stack);
		if (fish == null || !fish.custom()) {
			return null;
		}
		CompoundTag extra = ItemData.of(stack).extra();
		return extra.contains(CM) ? new Sizing.Size(extra.getIntOr(CM, 0), extra.getIntOr(GRAMS, 0), extra.getIntOr(SHARE, 0) / 1000.0) : null;
	}

	public static @Nullable Fish speciesOf(ItemStack stack) {
		return stack.isEmpty() ? null : FishCatalog.byItem(CustomItems.idOf(stack));
	}
}
