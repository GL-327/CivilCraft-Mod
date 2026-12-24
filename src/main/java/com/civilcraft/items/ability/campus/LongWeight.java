package com.civilcraft.items.ability.campus;

import com.civilcraft.core.Ids;
import com.civilcraft.core.Tasks;
import com.civilcraft.items.CustomItems;
import java.util.List;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.Holder;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.AttributeModifier.Operation;
import net.minecraft.world.entity.ai.attributes.Attributes;

/** Long Weight: in the other hand it takes whoever holds it to the bottom of the water, where they walk and dig as they do on land. Nothing knocks them over. */
final class LongWeight {
	private static final int PERIOD = 4;
	private static final Identifier ID = Ids.of("long_weight");

	private record Pull(Holder<Attribute> attribute, double amount, Operation how) {
	}

	private static final List<Pull> WET = List.of(
		new Pull(Attributes.WATER_MOVEMENT_EFFICIENCY, 1, Operation.ADD_VALUE),
		new Pull(Attributes.SUBMERGED_MINING_SPEED, 0.8, Operation.ADD_VALUE),
		// Water takes most of a fall away. With this somebody goes down three blocks a second and can still get up again by jumping.
		new Pull(Attributes.GRAVITY, 5, Operation.ADD_MULTIPLIED_TOTAL));
	private static final List<Pull> ALWAYS = List.of(new Pull(Attributes.KNOCKBACK_RESISTANCE, 1, Operation.ADD_VALUE));

	private LongWeight() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(PERIOD, () -> server.getPlayerList().getPlayers().forEach(LongWeight::hang)));
	}

	static void hang(ServerPlayer player) {
		boolean held = Campus.WEIGHT.equals(CustomItems.idOf(player.getOffhandItem())) && !player.isSpectator();
		ALWAYS.forEach(pull -> set(player, pull, held));
		WET.forEach(pull -> set(player, pull, held && player.isInWater() && !player.isPassenger() && !player.getAbilities().flying));
	}

	private static void set(ServerPlayer player, Pull pull, boolean on) {
		AttributeInstance value = player.getAttribute(pull.attribute);
		if (value == null || on == value.hasModifier(ID)) {
			return;
		}
		if (on) {
			value.addTransientModifier(new AttributeModifier(ID, pull.amount, pull.how));
		} else {
			value.removeModifier(ID);
		}
	}
}
