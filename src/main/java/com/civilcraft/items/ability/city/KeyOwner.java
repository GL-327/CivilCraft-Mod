package com.civilcraft.items.ability.city;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemData;
import com.civilcraft.items.Tooltips;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

/**
 * Whom a Key to the City was cut for. One without a name on it is cut for whoever has it in their pack first, and that is whom the city gave
 * it to. On the ground it waits for them: nobody else can pick it up and nothing destroys it.
 */
final class KeyOwner {
	private static final String OWNER = "cut_for";
	private static final String NAME = "cut_for_name";
	private static final int PERIOD = 10;
	/** One that falls out of a full pack falls this close to its owner. */
	private static final double NEAR = 2;

	private KeyOwner() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(PERIOD, KeyOwner::cut));
		ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
			if (entity instanceof ItemEntity lying && City.KEY.equals(CustomItems.idOf(lying.getItem()))) {
				keep(lying);
			}
		});
		Tooltips.addSection(Tooltips.LORE - 1, (stack, item, viewer, out) -> {
			String name = item.id().equals(City.KEY) ? name(stack) : "";
			if (!name.isEmpty()) {
				out.add(Component.empty().append(Txt.of("&7Cut for &f")).append(name));
			}
		});
	}

	private static void cut() {
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			Inventory pack = player.getInventory();
			for (int slot = 0; slot < pack.getContainerSize(); slot++) {
				ItemStack stack = pack.getItem(slot);
				if (!stack.isEmpty() && City.KEY.equals(CustomItems.idOf(stack))) {
					cut(player, stack);
				}
			}
		}
	}

	private static void cut(ServerPlayer player, ItemStack key) {
		if (owner(key).isEmpty()) {
			ItemData.editExtra(key, tag -> {
				tag.putString(OWNER, player.getStringUUID());
				tag.putString(NAME, player.getPlainTextName());
			});
		}
	}

	private static void keep(ItemEntity lying) {
		ItemStack key = lying.getItem().copy();
		if (owner(key).isEmpty()) {
			if (!(lying.level().getNearestPlayer(lying, NEAR) instanceof ServerPlayer player)) {
				return;
			}
			cut(player, key);
			lying.setItem(key);
		}
		lying.setTarget(UUID.fromString(owner(key)));
		lying.setPermanentlyInvulnerable(true);
		lying.setUnlimitedLifetime();
	}

	private static String owner(ItemStack key) {
		return ItemData.of(key).extra().getStringOr(OWNER, "");
	}

	static String name(ItemStack key) {
		return ItemData.of(key).extra().getStringOr(NAME, "");
	}

	/** Whether this key turns in their hand. */
	static boolean turnsFor(ServerPlayer player, ItemStack key) {
		cut(player, key);
		return player.getStringUUID().equals(owner(key));
	}
}
