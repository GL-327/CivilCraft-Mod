package com.civilcraft.items.ability.city;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.slayer.PlayerState;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.stats.damage.Strike;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;

/** Tells a real swing of one of the three weapons from a hit an ability deals and from hurried clicks that carry no weight. */
final class Swings {
	/** How far a weapon has to be wound up for its hit to count. */
	private static final float WOUND_UP = 0.8f;

	private static final class Last {
		long tick = -1;
		float strength;
	}

	private static final PlayerState<Last> LAST = PlayerState.of(Last::new);

	private Swings() {
	}

	static void init() {
		// The game has already reset the swing by the time the hit is worked out, so it is read as the attack begins.
		AttackEntityCallback.EVENT.register((player, level, hand, entity, hit) -> {
			if (player instanceof ServerPlayer striker) {
				Last last = LAST.get(striker);
				last.tick = Tasks.tick();
				last.strength = striker.getAttackStrengthScale(0.5f);
			}
			return InteractionResult.PASS;
		});
	}

	/** Whether this strike comes from the weapon {@code id} itself, however hurried. */
	static boolean with(Strike strike, String id) {
		ServerPlayer player = strike.player();
		return player != null && strike.kind() == Hit.Kind.MELEE && strike.source() != null && strike.source().getDirectEntity() == player
			&& id.equals(CustomItems.idOf(player.getMainHandItem()));
	}

	/** Whether this strike is a full swing of the weapon {@code id} itself. */
	static boolean full(Strike strike, String id) {
		if (!with(strike, id)) {
			return false;
		}
		Last last = LAST.peek(strike.player().getUUID());
		return last == null || last.tick != Tasks.tick() || last.strength >= WOUND_UP;
	}
}
