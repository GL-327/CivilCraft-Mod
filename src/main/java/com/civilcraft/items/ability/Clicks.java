package com.civilcraft.items.ability;

import com.civilcraft.core.Ids;
import com.civilcraft.core.Tasks;
import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityContext;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.slayer.PlayerState;
import java.util.HashMap;
import java.util.Map;
import java.util.function.BiPredicate;
import net.fabricmc.fabric.api.event.Event;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import org.jspecify.annotations.Nullable;

/**
 * Looks at every click with certain things before their abilities do. One press is one use, however long the button is held. A thing can be
 * used on blocks that would otherwise open and on creatures that would otherwise answer, and it can take a click for itself.
 */
public final class Clicks {
	/** Answers a click before the ability is asked and without what that costs. Null leaves it to the ability. */
	@FunctionalInterface
	public interface First {
		@Nullable InteractionResult click(ServerPlayer player);
	}

	private static final class Rule {
		private @Nullable First first;
		private @Nullable BiPredicate<ServerLevel, BlockPos> over;
		private @Nullable BiPredicate<ServerPlayer, LivingEntity> on;
	}

	private static final Map<String, Rule> RULES = new HashMap<>();
	private static final PlayerState<Press> PRESS = PlayerState.of(Press::new);

	private Clicks() {
	}

	/** One press of the button is one use of these. */
	public static void once(String... ids) {
		if (RULES.isEmpty()) {
			listen();
		}
		for (String id : ids) {
			RULES.computeIfAbsent(id, key -> new Rule());
		}
	}

	public static void first(String id, First first) {
		once(id);
		RULES.get(id).first = first;
	}

	/** It is used on these blocks, not what the block would do. Sneaking skips a block anyway. */
	public static void over(String id, BiPredicate<ServerLevel, BlockPos> blocks) {
		once(id);
		RULES.get(id).over = blocks;
	}

	/** It is used on these creatures. */
	public static void on(String id, BiPredicate<ServerPlayer, LivingEntity> creatures) {
		once(id);
		RULES.get(id).on = creatures;
	}

	private static void listen() {
		Identifier early = Ids.of("clicks");
		UseItemCallback.EVENT.addPhaseOrdering(early, Event.DEFAULT_PHASE);
		UseItemCallback.EVENT.register(early, (player, level, hand) ->
			player instanceof ServerPlayer clicker && hand == InteractionHand.MAIN_HAND && !clicker.isSpectator() ? click(clicker, null, null) : InteractionResult.PASS);
		UseBlockCallback.EVENT.addPhaseOrdering(early, Event.DEFAULT_PHASE);
		UseBlockCallback.EVENT.register(early, (player, level, hand, hit) ->
			player instanceof ServerPlayer clicker && hand == InteractionHand.MAIN_HAND && !clicker.isSpectator() ? click(clicker, hit.getBlockPos(), null) : InteractionResult.PASS);
		UseEntityCallback.EVENT.addPhaseOrdering(early, Event.DEFAULT_PHASE);
		UseEntityCallback.EVENT.register(early, (player, level, hand, entity, hit) ->
			player instanceof ServerPlayer clicker && hand == InteractionHand.MAIN_HAND && !clicker.isSpectator() && entity instanceof LivingEntity living
				? click(clicker, null, living) : InteractionResult.PASS);
		Abilities.onCast(use -> {
			if (RULES.containsKey(use.item().id())) {
				spent(use.player(), use.item().id());
			}
		});
	}

	/** What is left of this press of the button does nothing more. */
	public static void spent(ServerPlayer player, String id) {
		PRESS.get(player).spent(id, Tasks.tick());
	}

	private static InteractionResult click(ServerPlayer player, @Nullable BlockPos block, @Nullable LivingEntity creature) {
		String id = CustomItems.idOf(player.getMainHandItem());
		Rule rule = id == null ? null : RULES.get(id);
		if (rule == null) {
			return InteractionResult.PASS;
		}
		if (PRESS.get(player).goesOn(id, Tasks.tick())) {
			return InteractionResult.CONSUME;
		}
		InteractionResult answer = rule.first == null ? null : rule.first.click(player);
		if (answer != null) {
			return answer;
		}
		if (block != null && rule.over != null && !player.isShiftKeyDown() && rule.over.test(player.level(), block)) {
			return use(player, AbilityContext.block(block));
		}
		if (creature != null && rule.on != null && rule.on.test(player, creature)) {
			return use(player, AbilityContext.entity(creature, 0));
		}
		return InteractionResult.PASS;
	}

	private static InteractionResult use(ServerPlayer player, AbilityContext context) {
		return Abilities.fire(player, Trigger.RIGHT_CLICK, context) ? InteractionResult.SUCCESS_SERVER : InteractionResult.CONSUME;
	}
}
