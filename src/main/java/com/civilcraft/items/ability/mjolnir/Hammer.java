package com.civilcraft.items.ability.mjolnir;

import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemData;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.BundleContents;
import net.minecraft.world.item.component.ItemContainerContents;
import org.jspecify.annotations.Nullable;

/** Mjolnir as a stack: the unique id it carries, the stamp of a testing copy, and a look inside bundles and shulker boxes. */
public final class Hammer {
	public static final String ID = "mjolnir";
	private static final String UNIQUE = "mjolnir_id";
	private static final String TESTING = "mjolnir_testing";

	private Hammer() {
	}

	public static boolean is(ItemStack stack) {
		return !stack.isEmpty() && ID.equals(CustomItems.idOf(stack));
	}

	/** The id of the one real hammer, or null for a stack that has none. */
	public static @Nullable String uniqueId(ItemStack stack) {
		return ItemData.of(stack).extra().getString(UNIQUE).orElse(null);
	}

	/** The player a testing copy was made for, or null for a stack that is not one. */
	public static @Nullable String testingOwner(ItemStack stack) {
		return ItemData.of(stack).extra().getString(TESTING).orElse(null);
	}

	/** The one real stack, carrying {@code id}. */
	public static ItemStack unique(String id) {
		ItemStack stack = CustomItems.stack(ID, 1);
		ItemData.editExtra(stack, tag -> tag.putString(UNIQUE, id));
		return stack;
	}

	/** A copy for a creative player to try. It is never the hammer of the world. */
	public static ItemStack testing(String ownerUuid) {
		ItemStack stack = CustomItems.stack(ID, 1);
		ItemData.editExtra(stack, tag -> tag.putString(TESTING, ownerUuid));
		return stack;
	}

	public static boolean isTesting(ItemStack stack) {
		return testingOwner(stack) != null;
	}

	/** What to do with a hammer found inside something else. */
	public enum Fate {
		KEEP, REMOVE
	}

	/**
	 * Goes through a stack and everything nested in it (bundles, shulker boxes) and asks {@code judge} about every hammer. A hammer
	 * the judge removes is taken out of its carrier. Returns whether anything was removed, so the caller knows to put the changed
	 * carrier back. {@code found} is told of each hammer the judge kept.
	 */
	public static boolean sift(ItemStack stack, Function<ItemStack, Fate> judge) {
		boolean changed = false;
		ItemContainerContents box = stack.get(DataComponents.CONTAINER);
		if (box != null) {
			List<ItemStack> kept = new ArrayList<>();
			boolean inner = false;
			for (ItemStack in : box.itemCopies().toList()) {
				boolean gone = Hammer.is(in) && judge.apply(in) == Fate.REMOVE;
				inner |= gone;
				if (!gone) {
					inner |= sift(in, judge);
					kept.add(in);
				} else {
					kept.add(ItemStack.EMPTY);
				}
			}
			if (inner) {
				stack.set(DataComponents.CONTAINER, box.copyWithContents(kept.stream()));
				changed = true;
			}
		}
		BundleContents bundle = stack.get(DataComponents.BUNDLE_CONTENTS);
		if (bundle != null) {
			List<ItemStack> kept = new ArrayList<>();
			boolean inner = false;
			for (ItemStack in : bundle.itemCopies().toList()) {
				boolean gone = Hammer.is(in) && judge.apply(in) == Fate.REMOVE;
				inner |= gone;
				if (!gone) {
					inner |= sift(in, judge);
					kept.add(in);
				}
			}
			if (inner) {
				stack.set(DataComponents.BUNDLE_CONTENTS, bundle.copyWithContents(kept.stream()));
				changed = true;
			}
		}
		return changed;
	}

	/** Whether a hammer with this id is anywhere in or inside the stack. */
	public static boolean holds(ItemStack stack, @Nullable String id) {
		if (id == null || id.isBlank()) {
			return false;
		}
		if (is(stack) && id.equals(uniqueId(stack))) {
			return true;
		}
		ItemContainerContents box = stack.get(DataComponents.CONTAINER);
		if (box != null && box.itemCopies().anyMatch(in -> holds(in, id))) {
			return true;
		}
		BundleContents bundle = stack.get(DataComponents.BUNDLE_CONTENTS);
		return bundle != null && bundle.itemCopies().anyMatch(in -> holds(in, id));
	}
}
