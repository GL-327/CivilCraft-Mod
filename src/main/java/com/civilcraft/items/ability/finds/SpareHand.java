package com.civilcraft.items.ability.finds;

import com.civilcraft.core.Ids;
import com.civilcraft.core.Tasks;
import com.civilcraft.items.CustomItems;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;

/** The Spare Hand: held in the other hand it reaches for blocks. It is no help in a fight, because it only ever reaches for blocks. */
final class SpareHand {
	static final double REACH = 2;
	private static final int PERIOD = 5;
	private static final Identifier MODIFIER = Ids.of("spare_hand");

	private SpareHand() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(PERIOD, () -> server.getPlayerList().getPlayers().forEach(SpareHand::look)));
	}

	static void look(ServerPlayer player) {
		AttributeInstance reach = player.getAttribute(Attributes.BLOCK_INTERACTION_RANGE);
		if (reach == null) {
			return;
		}
		boolean held = Finds.HAND.equals(CustomItems.idOf(player.getOffhandItem()));
		if (held == reach.hasModifier(MODIFIER)) {
			return;
		}
		if (held) {
			reach.addTransientModifier(new AttributeModifier(MODIFIER, REACH, AttributeModifier.Operation.ADD_VALUE));
		} else {
			reach.removeModifier(MODIFIER);
		}
	}
}
