package com.civilcraft.tutorial;

import com.civilcraft.core.Ids;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.death.DeathChoice;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.text.Txt;
import com.civilcraft.world.labs.Parts;
import eu.pb4.polymer.resourcepack.api.PolymerResourcePackUtils;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.CustomData;
import org.jspecify.annotations.Nullable;

/**
 * The ring segments and aperture leaves the tutorial hands out for its practice ring. They only look like the real ones, which are
 * worth tens of thousands of coins: under the look is an empty enchanted book with a mark, which no store buys, no recipe takes and no
 * doorway accepts. One that is thrown away is gone, and what is left of them is taken back when the practice is over.
 */
final class PracticeItem {
	private static final String MARK = "civilcraft_practice";

	private PracticeItem() {
	}

	static void init() {
		UseItemCallback.EVENT.register((player, level, hand) -> use(player, hand));
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> use(player, hand));
		DeathChoice.leaveOut(stack -> part(stack) != null);
		// One that was thrown away or fell out on death never lies on the ground, so nobody can gather them.
		ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
			if (entity instanceof ItemEntity item && part(item.getItem()) != null) {
				Tasks.later(1, item::discard);
			}
		});
	}

	private static InteractionResult use(Player player, InteractionHand hand) {
		ItemStack held = player.getItemInHand(hand);
		String part = part(held);
		if (part == null || !(player instanceof ServerPlayer sp)) {
			return InteractionResult.PASS;
		}
		if (!Tutorial.fitPractice(sp, part)) {
			// One that outlived its practice in a chest.
			held.setCount(0);
			Txt.actionBar(sp, "&7It comes apart. It was only for practice.");
		}
		return InteractionResult.SUCCESS;
	}

	/** {@code pack} is whether the client has our resource pack. Without it the look is that of the plain item the real part is made on. */
	static ItemStack stack(String part, int count, boolean pack) {
		boolean segment = Parts.SEGMENT.equals(part);
		ItemStack stack = Icon.of(Items.ENCHANTED_BOOK).name(segment ? "&bPractice ring segment" : "&bPractice aperture leaf")
			.lore("&7For the practice ring in the", "&7doorway hall. Worth nothing.").stack();
		stack.set(DataComponents.ITEM_MODEL, pack ? Ids.of(segment ? Parts.SEGMENT : Parts.LEAF) : Identifier.withDefaultNamespace(segment ? "raw_iron" : "prismarine_shard"));
		stack.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, false);
		stack.set(DataComponents.MAX_STACK_SIZE, 16);
		CompoundTag tag = new CompoundTag();
		tag.putString(MARK, part);
		stack.set(DataComponents.CUSTOM_DATA, CustomData.of(tag));
		stack.setCount(count);
		return stack;
	}

	/** Which part a stack stands for, or null when it is not one of these. */
	static @Nullable String part(ItemStack stack) {
		CustomData data = stack.get(DataComponents.CUSTOM_DATA);
		String part = data == null ? "" : data.copyTag().getStringOr(MARK, "");
		return part.isEmpty() ? null : part;
	}

	/** Puts them in the pack. What does not fit is not handed out, since the ring takes an empty hand as well. False when some did not fit. */
	static boolean give(ServerPlayer player, String part, int count) {
		return player.getInventory().add(stack(part, count, PolymerResourcePackUtils.hasMainPack(player.connection)));
	}

	/** Takes one from the hand, or else from anywhere in the pack. */
	static void takeOne(ServerPlayer player, String part) {
		if (part.equals(part(player.getMainHandItem()))) {
			player.getMainHandItem().shrink(1);
			return;
		}
		Inventory pack = player.getInventory();
		for (int slot = 0; slot < pack.getContainerSize(); slot++) {
			if (part.equals(part(pack.getItem(slot)))) {
				pack.getItem(slot).shrink(1);
				return;
			}
		}
	}

	/** Takes every one back, whatever they are doing with it. */
	static void clear(ServerPlayer player) {
		Inventory pack = player.getInventory();
		for (int slot = 0; slot < pack.getContainerSize(); slot++) {
			if (part(pack.getItem(slot)) != null) {
				pack.setItem(slot, ItemStack.EMPTY);
			}
		}
		if (part(player.containerMenu.getCarried()) != null) {
			player.containerMenu.setCarried(ItemStack.EMPTY);
		}
	}
}
