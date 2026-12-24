package com.civilcraft.items.ability.city;

import com.civilcraft.core.Ids;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Pack;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.List;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomModelData;

/**
 * The pieces the goods are drawn with: the car, the bones, the dome and the rest from models/item/city, which {@code tools/city_props.py}
 * makes. The middle of a piece stands where the transform says, its front looks to +Z and at scale 1 sixteen of its units are a block.
 */
final class Parts {
	private Parts() {
	}

	static ItemStack stack(String name) {
		ItemStack stack = new ItemStack(Items.PAPER);
		stack.set(DataComponents.ITEM_MODEL, Ids.of("city/" + name));
		return stack;
	}

	/** A piece that takes a colour: the chalk marks. */
	static ItemStack stack(String name, int rgb) {
		ItemStack stack = stack(name);
		stack.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of(), List.of(), List.of(), List.of(rgb & 0xFFFFFF)));
		return stack;
	}

	/** A piece in the light of the place it stands in. */
	static ItemDisplayElement shaded(String name, Xf xf) {
		return Displays.item(stack(name), xf);
	}

	/** A piece that is as bright by night as by day. */
	static ItemDisplayElement lit(String name, Xf xf) {
		return Displays.fullBright(Displays.item(stack(name), xf));
	}

	static ItemDisplayElement lit(String name, int rgb, Xf xf) {
		return Displays.fullBright(Displays.item(stack(name, rgb), xf));
	}

	/** One of the goods itself, the thing and not its picture. Its transforms go through {@link #own}. */
	static ItemDisplayElement thing(String id, Xf xf) {
		return Displays.fullBright(Displays.item(Pack.solid(CustomItems.stack(id, 1)), own(xf), ItemDisplayContext.NONE));
	}

	/** The transform for {@link #thing}: the client turns what a display holds half round, and only our own pieces turn themselves back. */
	static Xf own(Xf xf) {
		return xf.rotY(180);
	}
}
