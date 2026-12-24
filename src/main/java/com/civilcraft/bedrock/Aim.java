package com.civilcraft.bedrock;

import com.civilcraft.core.config.Config;
import com.civilcraft.stats.damage.Damage;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Aim help for Bedrock players, who have no mouse to aim with. A swing at nothing lands on a hostile mob that is within
 * reach and a few degrees off where they look. An arrow or thrown weapon bends a little toward the nearest target in a
 * narrow cone for the first part of its flight. Nothing turns the player's view and nothing locks on. Against another
 * player every cone is narrower, and only where PvP is allowed.
 */
public final class Aim {
	private static final int MAX_FLIGHTS = 256;
	/** A swing must be this charged to be helped, so a stream of clicks is not. */
	private static final float MIN_CHARGE = 0.5f;

	private static final class Flight {
		final AbstractArrow arrow;
		final LivingEntity target;
		int left;

		Flight(AbstractArrow arrow, LivingEntity target, int left) {
			this.arrow = arrow;
			this.target = target;
			this.left = left;
		}
	}

	private static final Map<UUID, Flight> FLIGHTS = new HashMap<>();

	private Aim() {
	}

	static void init() {
		ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
			if (entity instanceof AbstractArrow arrow && arrow.getOwner() instanceof ServerPlayer owner && FLIGHTS.size() < MAX_FLIGHTS) {
				launched(arrow, owner);
			}
		});
		ServerTickEvents.END_SERVER_TICK.register(server -> bend());
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> FLIGHTS.clear());
	}

	static boolean on(ServerPlayer player) {
		return Config.get().bedrockAim && Platform.assisted(player) && Bedrock.prefs(player).aim;
	}

	/** Whether a thing is worth helping a player hit: a hostile mob, or a player they may fight. */
	static boolean target(ServerPlayer from, LivingEntity entity) {
		if (entity == from || !entity.isAlive() || entity.isSpectator()) {
			return false;
		}
		if (entity instanceof ServerPlayer other) {
			return Damage.pvpAllowed(from, other);
		}
		return entity instanceof Enemy || entity instanceof Mob mob && mob.getTarget() == from;
	}

	// Melee

	/** Called as a swing at nothing arrives, before the game resets the cooldown. */
	public static void swung(ServerPlayer player) {
		if (!on(player) || player.isSpectator() || player.getAttackStrengthScale(0.5f) < MIN_CHARGE || !(player.level() instanceof ServerLevel level)) {
			return;
		}
		ItemStack stack = player.getMainHandItem();
		if (stack.has(DataComponents.PIERCING_WEAPON) || !stack.isItemEnabled(level.enabledFeatures()) || player.cannotAttackWithItem(stack, 5)) {
			return;
		}
		Config config = Config.get();
		LivingEntity hit = pick(player, stack, level, config);
		if (hit == null) {
			return;
		}
		// The same hook a real attack goes through, so what refuses an attack refuses this one.
		if (AttackEntityCallback.EVENT.invoker().interact(player, level, InteractionHand.MAIN_HAND, hit, null) == InteractionResult.PASS) {
			player.attack(hit);
		}
	}

	private static LivingEntity pick(ServerPlayer player, ItemStack stack, ServerLevel level, Config config) {
		Vec3 eye = player.getEyePosition();
		Vec3 look = player.getLookAngle();
		double reach = player.entityInteractionRange() + config.bedrockMeleeSlack + 2;
		LivingEntity best = null;
		double bestAngle = Double.MAX_VALUE;
		for (LivingEntity entity : level.getEntitiesOfClass(LivingEntity.class, new AABB(eye, eye).inflate(reach), each -> target(player, each))) {
			AABB box = entity.getBoundingBox();
			if (!player.isWithinAttackRange(stack, box, config.bedrockMeleeSlack)) {
				continue;
			}
			Vec3 to = box.getCenter().subtract(eye);
			double angle = Cone.angle(look.x, look.y, look.z, to.x, to.y, to.z);
			double limit = Cone.half(config.bedrockMeleeCone, entity instanceof ServerPlayer, config.bedrockPlayerCone);
			if (angle <= limit && angle < bestAngle && player.hasLineOfSight(entity)) {
				best = entity;
				bestAngle = angle;
			}
		}
		return best;
	}

	// Ranged

	private static void launched(AbstractArrow arrow, ServerPlayer owner) {
		Vec3 velocity = arrow.getDeltaMovement();
		// An arrow loaded from a saved chunk is not a shot just fired: this one has to start at the shooter's hands.
		if (!on(owner) || velocity.lengthSqr() < 0.25 || arrow.distanceToSqr(owner) > 9 || arrow.level() != owner.level()) {
			return;
		}
		Config config = Config.get();
		LivingEntity best = null;
		double bestDistance = Double.MAX_VALUE;
		AABB around = arrow.getBoundingBox().inflate(config.bedrockRangedRange);
		for (LivingEntity entity : arrow.level().getEntitiesOfClass(LivingEntity.class, around, each -> target(owner, each))) {
			Vec3 to = entity.getBoundingBox().getCenter().subtract(arrow.position());
			double distance = to.length();
			double limit = Cone.half(config.bedrockRangedCone, entity instanceof ServerPlayer, config.bedrockPlayerCone);
			if (distance <= config.bedrockRangedRange && distance < bestDistance && Cone.inside(velocity.x, velocity.y, velocity.z, to.x, to.y, to.z, limit)
				&& owner.hasLineOfSight(entity)) {
				best = entity;
				bestDistance = distance;
			}
		}
		if (best != null) {
			FLIGHTS.put(arrow.getUUID(), new Flight(arrow, best, config.bedrockRangedTicks));
		}
	}

	private static void bend() {
		if (FLIGHTS.isEmpty()) {
			return;
		}
		double degrees = Config.get().bedrockRangedBend;
		List<UUID> done = new ArrayList<>();
		for (Map.Entry<UUID, Flight> entry : FLIGHTS.entrySet()) {
			Flight flight = entry.getValue();
			AbstractArrow arrow = flight.arrow;
			Vec3 velocity = arrow.getDeltaMovement();
			// An arrow that has stuck in something has stopped.
			if (--flight.left < 0 || arrow.isRemoved() || !flight.target.isAlive() || flight.target.level() != arrow.level() || velocity.lengthSqr() < 0.04) {
				done.add(entry.getKey());
				continue;
			}
			Vec3 to = flight.target.getBoundingBox().getCenter().subtract(arrow.position());
			double[] turned = Cone.bend(velocity.x, velocity.y, velocity.z, to.x, to.y, to.z, degrees);
			arrow.setDeltaMovement(turned[0], turned[1], turned[2]);
			arrow.needsSync = true;
		}
		done.forEach(FLIGHTS::remove);
	}
}
