package com.civilcraft.items.ability.city;

import com.civilcraft.items.ItemData;
import java.util.HashSet;
import java.util.Set;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

/**
 * One of the goods that is somewhere else for a moment, in the air or over a fire. The thing itself never leaves its owner's pack. It is
 * only drawn as nothing there. For that its stack carries a number, and a number that nothing answers to means nothing, so a crash cannot
 * leave a thing that nobody sees.
 */
final class Away {
	private static final String TAG = "thrown";
	/** How far around its owner it is looked for when it was dropped meanwhile. */
	private static final double NEAR = 24;
	private static final Set<Long> OUT = new HashSet<>();

	private final ServerPlayer owner;
	private final long number;
	private boolean back;

	Away(ServerPlayer owner, ItemStack stack) {
		this.owner = owner;
		number = owner.getRandom().nextLong();
		OUT.add(number);
		ItemData.editExtra(stack, tag -> tag.putLong(TAG, number));
	}

	/** Whether this very stack is somewhere else right now. */
	static boolean isOut(ItemStack stack) {
		return !OUT.isEmpty() && OUT.contains(number(stack));
	}

	private static long number(ItemStack stack) {
		return stack.isEmpty() ? 0 : ItemData.of(stack).extra().getLongOr(TAG, 0);
	}

	/** It is there again, wherever its owner has put it meanwhile. Taking the number off makes the game draw it anew. */
	void back() {
		if (back) {
			return;
		}
		back = true;
		OUT.remove(number);
		Inventory pack = owner.getInventory();
		for (int slot = 0; slot < pack.getContainerSize(); slot++) {
			wipe(pack.getItem(slot));
		}
		wipe(owner.containerMenu.getCarried());
		for (ItemEntity lying : owner.level().getEntitiesOfClass(ItemEntity.class, owner.getBoundingBox().inflate(NEAR), entity -> number(entity.getItem()) == number)) {
			ItemStack stack = lying.getItem().copy();
			wipe(stack);
			lying.setItem(stack);
		}
	}

	private void wipe(ItemStack stack) {
		if (number(stack) == number) {
			ItemData.editExtra(stack, tag -> tag.remove(TAG));
		}
	}
}
