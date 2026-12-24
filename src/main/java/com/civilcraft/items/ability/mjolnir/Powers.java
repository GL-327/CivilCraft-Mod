package com.civilcraft.items.ability.mjolnir;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.Tester;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.hud.ActionBar;
import com.civilcraft.core.text.Txt;
import com.civilcraft.drius.Drius;
import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.Pack;
import com.civilcraft.items.ability.mjolnir.MjolnirRules.Cause;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.items.ability.slayer.PlayerState;
import com.civilcraft.mixin.gather.LivingUseAccessor;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.items.CustomItems;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Telegraph;
import com.civilcraft.vfx.Vfx;
import com.civilcraft.vfx.Xf;
import com.mojang.datafixers.util.Pair;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundGameEventPacket;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.network.protocol.game.ClientboundSetEquipmentPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.saveddata.WeatherData;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * What Mjolnir does in a hand. Worthy hands get the blow with its chained lightning, the throw, the steered flight on a storm
 * charge, the storm call, the call of the weather and toughness while it is held. An unworthy hand gets almost nothing.
 *
 * <p>Controls. Tap use: throw it, or call it back if it is away. Hold use: spin up and fly, steering with the eyes. Sneak and tap use:
 * call the storm where you look, or call it back. Sneak and hold use for a second and a half: call or clear a thunderstorm.
 */
public final class Powers {
	static final int STORM = 0x9CC9FF;
	static final int SCORCH = 0x2B2D3F;
	/** Ticks of a press that still count as a tap. */
	private static final int TAP = 6;
	private static final int WEATHER_HOLD = 30;
	/** With no word from the button for this long it has come up, and the next press starts anew. */
	private static final int RELEASED = 8;
	private static final int GRACE = 5;
	private static final int LOOK_AHEAD = 12;
	private static final int SPIN_FLAG = 4;
	private static final String[] LINES = {
		"It will not rise for you.", "It is only heavy in your hand.", "Not yours. Put it down.", "It has not made up its mind about you, and it will not."
	};

	private static final class Thrown {
		@Nullable String id;
		@Nullable ServerPlayer thrower;
		ServerLevel level;
		Vec3 pos;
		Vec3 dir;
		Vec3 start;
		boolean back;
		int age;
		final Set<UUID> struck = new HashSet<>();
		Scene scene;
		ItemDisplayElement element;
	}

	static final class Run {
		double charge = Config.get().mjolnirChargeMax;
		long askedAt = Long.MIN_VALUE / 2;
		boolean spent;
		long pressAt = -1;
		boolean sneak;
		boolean done;
		boolean flying;
		ServerLevel level;
		Vec3 dir = Vec3.ZERO;
		Vec3 last = Vec3.ZERO;
		int age;
		int stuck;
		double speed;
		long stormReady;
		long throwReady;
		long lineAt;
		@Nullable Thrown thrown;
		@Nullable Scene ribbon;
	}

	private static final PlayerState<Run> RUNS = PlayerState.of(Run::new, run -> {
		if (run.ribbon != null) {
			run.ribbon.stop();
		}
		if (run.thrown != null) {
			run.thrown.scene.stop();
		}
	});
	private static boolean ready;
	/** Set while the hammer in the air is landing its own blow, so that one counts though the hand is empty. */
	private static boolean striking;

	private Powers() {
	}

	public static void init() {
		if (ready) {
			return;
		}
		ready = true;
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(1, Powers::tick));
		DamageEvents.BEFORE_HIT.register(strike -> {
			if (!Config.get().mjolnir) {
				return;
			}
			ServerPlayer attacker = strike.player();
			if (attacker != null && strike.victim() != attacker && Hammer.is(attacker.getMainHandItem()) && (!Mjolnir.worthy(attacker) || !striking && out(attacker))) {
				// An unworthy hand does nothing, and neither does the shadow of a hammer that is out flying.
				strike.multiply(0);
			}
			if (strike.victim() instanceof ServerPlayer victim && Config.get().mjolnirMight && Hammer.is(victim.getMainHandItem()) && Mjolnir.worthy(victim)) {
				strike.multiply(MjolnirRules.damageTaken(cause(strike.source()), Config.get().mjolnirToughHard, Config.get().mjolnirToughSoft));
			}
		});
	}

	private static Cause cause(@Nullable DamageSource source) {
		if (source == null) {
			return Cause.OTHER;
		}
		if (source.is(DamageTypeTags.IS_LIGHTNING)) {
			return Cause.LIGHTNING;
		}
		if (source.is(DamageTypeTags.IS_FIRE)) {
			return Cause.FIRE;
		}
		if (source.is(DamageTypeTags.IS_EXPLOSION)) {
			return Cause.EXPLOSION;
		}
		return source.is(DamageTypeTags.IS_FALL) ? Cause.FALL : Cause.OTHER;
	}

	private static boolean wielding(ServerPlayer player) {
		return Config.get().mjolnir && Hammer.is(player.getMainHandItem()) && Mjolnir.worthy(player);
	}

	// Abilities

	/** The blow: lightning on the one hit that jumps to a few enemies near it. */
	public static boolean blow(AbilityUse use) {
		ServerPlayer player = use.player();
		LivingEntity target = use.context().target();
		Config config = Config.get();
		if (!config.mjolnir || !config.mjolnirMelee || target == null || !Mjolnir.worthy(player) || target == player) {
			return false;
		}
		double amount = use.context().amount() > 0 ? use.context().amount() : Damage.meleeBase(player);
		ServerLevel level = use.level();
		Vec3 at = middle(target);
		lightning(level, target.position(), player);
		Damage.knockback(target, player.position(), config.mjolnirKnockback);
		chain(player, level, target, amount);
		Sfx.play(level, at, SoundEvents.LIGHTNING_BOLT_IMPACT, 0.9f, 1.1f);
		return true;
	}

	/** Jumps from {@code first} to the nearest enemies, each weaker than the last. */
	private static void chain(ServerPlayer player, ServerLevel level, LivingEntity first, double amount) {
		Config config = Config.get();
		Set<UUID> hit = new HashSet<>();
		hit.add(first.getUUID());
		LivingEntity from = first;
		for (int jump = 0; jump < config.mjolnirChainTargets; jump++) {
			LivingEntity next = null;
			double best = Double.MAX_VALUE;
			for (LivingEntity candidate : Gear.nearby(level, from.position(), config.mjolnirChainRadius, Gear.enemies(player))) {
				double distance = candidate.distanceToSqr(from);
				if (!hit.contains(candidate.getUUID()) && distance < best) {
					best = distance;
					next = candidate;
				}
			}
			if (next == null) {
				return;
			}
			Fx.bolt(level, middle(from), middle(next), STORM, 6);
			Damage.deal(next, player, Hit.melee(MjolnirRules.chainDamage(amount * config.mjolnirChainShare, jump, config.mjolnirChainFalloff)).ignoringIFrames().knockback(0));
			Sfx.burst(level, middle(next), ParticleTypes.ELECTRIC_SPARK, 14, 0.3);
			hit.add(next.getUUID());
			from = next;
		}
	}

	/** Called for use and for sneak and use. It starts a press; the tick works out what the press was. */
	public static boolean press(AbilityUse use) {
		ServerPlayer player = use.player();
		if (!Config.get().mjolnir) {
			return false;
		}
		if (!Mjolnir.worthy(player)) {
			refuse(player);
			return false;
		}
		Run run = RUNS.get(player);
		long now = Tasks.tick();
		boolean heldDown = now - run.askedAt < RELEASED;
		run.spent &= heldDown;
		run.askedAt = now;
		if (run.spent) {
			return false;
		}
		if (run.pressAt >= 0 || run.flying) {
			return true;
		}
		if (player.isPassenger()) {
			return false;
		}
		run.pressAt = now;
		run.sneak = player.isShiftKeyDown();
		run.done = false;
		player.startUsingItem(InteractionHand.MAIN_HAND);
		return true;
	}

	/** The line, the sparks and the low sound of a hammer that will not rise. */
	public static void refuse(ServerPlayer player) {
		Run run = RUNS.get(player);
		long now = Tasks.tick();
		ServerLevel level = player.level();
		Vec3 hand = player.getEyePosition().add(player.getLookAngle().scale(0.7)).add(0, -0.5, 0);
		Sfx.burst(level, hand, ParticleTypes.ELECTRIC_SPARK, 5, 0.12);
		if (now - run.lineAt > 160) {
			run.lineAt = now;
			ActionBar.flash(player, Txt.of("&7" + LINES[level.getRandom().nextInt(LINES.length)]), 50);
			Sfx.playTo(player, SoundEvents.BEACON_DEACTIVATE, 0.5f, 0.5f);
		}
	}

	// The tick

	private static void tick() {
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			Run run = RUNS.peek(player.getUUID());
			boolean holds = Hammer.is(player.getMainHandItem());
			if (holds && Config.get().mjolnir && !Mjolnir.worthy(player)) {
				unworthy(player);
			}
			if (run == null) {
				if (holds && player.tickCount % 40 == 0 && wielding(player)) {
					might(player);
					spark(player);
				}
				continue;
			}
			rest(player, run);
			if (run.thrown != null) {
				flyThrown(player, run);
			}
			if (run.flying) {
				fly(player, run);
			} else if (run.pressAt >= 0) {
				press(player, run);
			}
			if (holds && player.tickCount % 40 == 0 && wielding(player)) {
				might(player);
				spark(player);
			}
		}
	}

	private static void unworthy(ServerPlayer player) {
		if (player.tickCount % 4 == 0) {
			player.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 10, Gear.slowAmplifier(Config.get().mjolnirUnworthySlow), true, false, false));
			player.setSprinting(false);
		}
		if (player.tickCount % 60 == 0) {
			refuse(player);
		}
	}

	/** A worthy holder tires more slowly. */
	private static void might(ServerPlayer player) {
		if (Config.get().mjolnirMight) {
			var food = player.getFoodData();
			food.setSaturation(Math.min(food.getFoodLevel(), food.getSaturationLevel() + 0.3f));
		}
	}

	/** A faint flicker on the hammer while a worthy hand has it. */
	private static void spark(ServerPlayer player) {
		Vec3 hand = player.getEyePosition().add(player.getLookAngle().scale(0.8)).add(0, -0.45, 0);
		Sfx.burst(player.level(), hand, ParticleTypes.ELECTRIC_SPARK, 2, 0.05);
	}

	/** The storm charge fills while the hammer is not carrying anyone, quickest in thunder. */
	private static void rest(ServerPlayer player, Run run) {
		Config config = Config.get();
		Level level = player.level();
		boolean rain = level.isRainingAt(player.blockPosition());
		run.charge = MjolnirRules.charge(run.charge, config.mjolnirChargeMax, run.flying, rain, level.isRainingAt(player.blockPosition()) && level.isThundering(),
			config.mjolnirChargeDrain, config.mjolnirChargeRefill, config.mjolnirRainFactor, config.mjolnirThunderFactor);
		if (run.pressAt < 0 && !run.flying && run.thrown == null && run.charge >= config.mjolnirChargeMax) {
			if (player.tickCount % 200 == 0 && !Hammer.is(player.getMainHandItem())) {
				RUNS.remove(player.getUUID());
			}
		}
	}

	private static void press(ServerPlayer player, Run run) {
		long age = Tasks.tick() - run.pressAt;
		boolean holding = Abilities.holding(player);
		if (!holding) {
			if (!run.done) {
				if (run.sneak) {
					if (run.thrown != null) {
						recall(player, run);
					} else {
						storm(player, run);
					}
				} else {
					tap(player, run);
				}
			}
			run.pressAt = -1;
		} else if (!run.done && !run.sneak && age >= TAP) {
			run.done = true;
			startFlight(player, run);
		} else if (!run.done && run.sneak && age >= WEATHER_HOLD) {
			run.done = true;
			weather(player);
		}
	}

	private static void tap(ServerPlayer player, Run run) {
		if (run.thrown != null) {
			recall(player, run);
		} else {
			throwHammer(player, run);
		}
	}

	// The throw

	private static void throwHammer(ServerPlayer player, Run run) {
		Config config = Config.get();
		if (!config.mjolnirThrow) {
			ActionBar.flash(player, Txt.of("&7It stays in your hand today"), 30);
			return;
		}
		if (Tasks.tick() < run.throwReady && !Tester.isActive(player)) {
			return;
		}
		ServerLevel level = player.level();
		Thrown thrown = new Thrown();
		thrown.level = level;
		thrown.start = player.getEyePosition().add(0, -0.3, 0);
		thrown.pos = thrown.start;
		thrown.dir = player.getLookAngle().normalize();
		thrown.scene = Scene.at(level, thrown.start).budget(SceneVfx.Kind.ESSENTIAL, 1);
		ItemStack shown = Pack.solid(CustomItems.stack(Hammer.ID, 1));
		thrown.element = thrown.scene.add(Displays.viewRange(Displays.fullBright(
			Displays.item(shown, Xf.at(0, 0, 0).scale(1.6f))), 64f));
		thrown.scene.lifetime(20 * 40).start();
		run.thrown = thrown;
		ItemStack held = player.getMainHandItem();
		thrown.id = Hammer.uniqueId(held) != null ? Hammer.uniqueId(held) : Hammer.testingOwner(held);
		thrown.thrower = player;
		redraw(player);
		run.throwReady = Tasks.tick() + Math.round(config.mjolnirThrowCooldown * 20);
		Sfx.play(level, thrown.start, SoundEvents.TRIDENT_THROW.value(), 1f, 0.6f);
	}

	private static void flyThrown(ServerPlayer player, Run run) {
		Thrown thrown = run.thrown;
		Config config = Config.get();
		if (thrown.level != player.level() || !player.isAlive() || !Config.get().mjolnirThrow || !carries(player)) {
			end(run);
			return;
		}
		thrown.age++;
		Vec3 here = thrown.pos;
		double speed = config.mjolnirThrowSpeed;
		if (!thrown.back) {
			Vec3 next = here.add(thrown.dir.scale(speed));
			BlockHitResult wall = thrown.level.clip(new ClipContext(here, next, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
			List<LivingEntity> hit = Gear.along(player, here, next, 0.8);
			if (!hit.isEmpty()) {
				LivingEntity first = hit.get(0);
				striking = true;
				try {
					Damage.deal(first, player, Hit.melee(Damage.meleeBase(player) * config.mjolnirThrowBlows).ignoringIFrames().knockback(0));
					lightning(thrown.level, first.position(), player);
					chain(player, thrown.level, first, Damage.meleeBase(player) * config.mjolnirThrowBlows);
				} finally {
					striking = false;
				}
				thrown.back = true;
			} else if (wall.getType() == HitResult.Type.BLOCK) {
				thrown.pos = wall.getLocation();
				lightning(thrown.level, wall.getLocation(), player);
				thrown.back = true;
			} else {
				thrown.pos = next;
				if (next.distanceTo(thrown.start) > config.mjolnirThrowRange) {
					thrown.back = true;
				}
			}
		} else {
			Vec3 target = player.position().add(0, player.getBbHeight() * 0.6, 0);
			Vec3 toward = target.subtract(here);
			if (toward.length() < 1.6) {
				Sfx.play(thrown.level, target, SoundEvents.ANVIL_LAND, 0.6f, 1.4f);
				end(run);
				return;
			}
			thrown.pos = here.add(toward.normalize().scale(Math.min(toward.length(), speed * 1.3)));
		}
		if (run.thrown != null) {
			float spin = thrown.age * 40f;
			thrown.scene.tween(thrown.element, Xf.at(thrown.pos.subtract(thrown.start)).rotX(spin).scale(1.6f), 1);
			if (thrown.age % 2 == 0) {
				Sfx.burst(thrown.level, thrown.pos, ParticleTypes.ELECTRIC_SPARK, 3, 0.05);
			}
		}
	}

	private static boolean carries(ServerPlayer player) {
		for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
			if (Hammer.is(player.getInventory().getItem(i))) {
				return true;
			}
		}
		return false;
	}

	private static void recall(ServerPlayer player, Run run) {
		if (run.thrown != null) {
			run.thrown.back = true;
			Sfx.play(player.level(), run.thrown.pos, SoundEvents.TRIDENT_RETURN, 1f, 0.9f);
		}
	}

	private static void end(Run run) {
		if (run.thrown != null) {
			run.thrown.scene.stop();
			ServerPlayer thrower = run.thrown.thrower;
			run.thrown = null;
			redraw(thrower);
		}
	}

	/** Whether this very stack is flying right now, so that nobody sees it in the hand as well. */
	public static boolean inTheAir(ItemStack stack) {
		String id = Hammer.uniqueId(stack) != null ? Hammer.uniqueId(stack) : Hammer.testingOwner(stack);
		if (id == null) {
			return false;
		}
		for (UUID who : RUNS.ids()) {
			Run run = RUNS.peek(who);
			if (run != null && run.thrown != null && id.equals(run.thrown.id)) {
				return true;
			}
		}
		return false;
	}

	/** Sends the hand again to its owner and to everybody who sees them. */
	private static void redraw(ServerPlayer player) {
		if (player == null || player.hasDisconnected()) {
			return;
		}
		player.inventoryMenu.sendAllDataToRemote();
		player.level().getChunkSource().sendToTrackingPlayers(player,
			new ClientboundSetEquipmentPacket(player.getId(), List.of(Pair.of(EquipmentSlot.MAINHAND, player.getMainHandItem().copy()))));
	}

	// The flight

	private static void startFlight(ServerPlayer player, Run run) {
		Config config = Config.get();
		if (!config.mjolnirFlight) {
			ActionBar.flash(player, Txt.of("&7It does not carry anyone today"), 30);
			return;
		}
		if (!MjolnirRules.canSpin(run.charge, config.mjolnirChargeMax, config.mjolnirSpinShare)) {
			ActionBar.flash(player, Txt.of("&cThere is no storm left in it"), 30);
			run.spent = true;
			run.pressAt = -1;
			return;
		}
		run.flying = true;
		run.level = player.level();
		run.dir = player.getLookAngle().normalize();
		run.last = player.position();
		run.age = 0;
		run.stuck = 0;
		run.speed = 0;
		run.ribbon = Vfx.trail(player, STORM, 0.7, 20 * 30);
		((LivingUseAccessor) player).civilcraft$setLivingFlag(SPIN_FLAG, true);
		Sfx.play(run.level, player.position(), SoundEvents.LIGHTNING_BOLT_THUNDER, 0.7f, 1.2f);
		Fx.ring(run.level, player.position().add(0, 0.2, 0), 2.4, STORM, 10);
	}

	private static void fly(ServerPlayer player, Run run) {
		Config config = Config.get();
		if (player.level() != run.level || player.isPassenger() || Drius.locked(player) || !config.mjolnirFlight || !config.mjolnir) {
			land(player, run, false);
			return;
		}
		player.resetFallDistance();
		if (!Abilities.holding(player) || !Hammer.is(player.getMainHandItem())) {
			land(player, run, true);
			return;
		}
		Vec3 pos = player.position();
		Vec3 look = player.getLookAngle().normalize();
		double[] turned = MjolnirRules.steer(new double[] {run.dir.x, run.dir.y, run.dir.z}, new double[] {look.x, look.y, look.z}, config.mjolnirTurnDegrees);
		run.dir = new Vec3(turned[0], turned[1], turned[2]).normalize();
		double gained = pos.subtract(run.last).dot(run.dir);
		run.last = pos;
		run.stuck = run.age > GRACE && gained < run.speed * 0.2 ? run.stuck + 1 : 0;
		if (run.stuck >= 3) {
			land(player, run, false);
			return;
		}
		run.age++;
		if (run.charge <= 0.01) {
			ActionBar.flash(player, Txt.of("&cThe storm in it is spent"), 30);
			land(player, run, true);
			return;
		}
		double speed = MjolnirRules.flightSpeed(run.age, config.mjolnirFlightRamp, config.mjolnirFlightStart, config.mjolnirFlightTop, run.charge / config.mjolnirChargeMax);
		Vec3 body = player.position().add(0, player.getBbHeight() * 0.5, 0);
		BlockPos ahead = BlockPos.containing(pos.add(run.dir.scale(speed * LOOK_AHEAD)));
		if (!run.level.hasChunkAt(ahead) || !run.level.getWorldBorder().isWithinBounds(ahead)) {
			// The land has not arrived yet. Ease down and wait for it.
			speed = Math.max(0.3, run.speed * 0.8);
		}
		run.speed = speed;
		BlockHitResult wall = run.age <= GRACE ? null : run.level.clip(new ClipContext(body, body.add(run.dir.scale(speed + 0.6)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
		if (wall != null && wall.getType() == HitResult.Type.BLOCK) {
			land(player, run, false);
			return;
		}
		player.setDeltaMovement(run.dir.scale(speed));
		player.connection.send(new ClientboundSetEntityMotionPacket(player));
		if (run.age % 2 == 0) {
			Sfx.burst(run.level, body.add(run.dir.scale(-0.6)), ParticleTypes.ELECTRIC_SPARK, 4, 0.12);
			double share = run.charge / config.mjolnirChargeMax;
			ActionBar.flash(player, Txt.of((share < 0.25 ? "&c" : "&b") + "Storm " + Math.round(share * 100) + "%  &7" + Math.round(speed * 20) + " blocks a second"), 6);
		}
		if (run.age % 14 == 0) {
			Sfx.play(run.level, body, SoundEvents.LIGHTNING_BOLT_IMPACT, 0.25f, 1.5f);
		}
	}

	/** Ends the flight. The way it was going is kept when the button came up, and dropped when something was in the way. */
	private static void land(ServerPlayer player, Run run, boolean keepGoing) {
		if (keepGoing && run.speed > 0) {
			player.setDeltaMovement(run.dir.scale(Math.min(run.speed, 1.2)));
		} else {
			player.setDeltaMovement(run.dir.scale(-0.1));
		}
		player.connection.send(new ClientboundSetEntityMotionPacket(player));
		run.flying = false;
		run.pressAt = -1;
		run.spent = true;
		run.askedAt = Tasks.tick();
		if (run.ribbon != null) {
			run.ribbon.stop();
			run.ribbon = null;
		}
		((LivingUseAccessor) player).civilcraft$setLivingFlag(SPIN_FLAG, false);
		if (Abilities.holding(player)) {
			player.stopUsingItem();
		}
		// A soft landing: the fall is wiped now and for a second after.
		for (int i = 0; i <= 20; i += 4) {
			Tasks.later(Math.max(1, i), player::resetFallDistance);
		}
		Sfx.play(player.level(), player.position(), SoundEvents.LIGHTNING_BOLT_IMPACT, 0.6f, 0.9f);
	}

	// The storm call

	private static void storm(ServerPlayer player, Run run) {
		Config config = Config.get();
		if (!config.mjolnirStorm) {
			ActionBar.flash(player, Txt.of("&7The sky is quiet today"), 30);
			return;
		}
		long now = Tasks.tick();
		if (now < run.stormReady && !Tester.isActive(player)) {
			ActionBar.flash(player, Txt.of("&cThe storm needs " + Math.ceil((run.stormReady - now) / 20.0) + "s more"), 30);
			return;
		}
		ServerLevel level = player.level();
		Vec3 eye = player.getEyePosition();
		BlockHitResult sight = level.clip(new ClipContext(eye, eye.add(player.getLookAngle().scale(config.mjolnirStormRange)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
		Vec3 centre = sight.getType() == HitResult.Type.BLOCK ? sight.getLocation() : eye.add(player.getLookAngle().scale(config.mjolnirStormRange));
		if (sight.getType() != HitResult.Type.BLOCK) {
			centre = new Vec3(centre.x, level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(centre.x), (int) Math.floor(centre.z)), centre.z);
		}
		run.stormReady = now + Math.round(config.mjolnirStormCooldown * 20);
		Vec3 where = centre;
		double radius = config.mjolnirStormRadius;
		Telegraph.circle(level, where, radius, config.mjolnirStormWarning, 0x7FB4FF);
		Sfx.play(level, where, SoundEvents.LIGHTNING_BOLT_THUNDER, 1.2f, 0.5f);
		double blow = Damage.meleeBase(player) * config.mjolnirStormBlows;
		List<double[]> spots = MjolnirRules.strikeSpots(config.mjolnirStormStrikes, radius, level.getRandom().nextLong());
		for (int i = 0; i < spots.size(); i++) {
			double[] spot = spots.get(i);
			int delay = config.mjolnirStormWarning + i * 3;
			Tasks.later(delay, () -> {
				Vec3 at = new Vec3(where.x + spot[0], where.y, where.z + spot[1]);
				int top = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) Math.floor(at.x), (int) Math.floor(at.z));
				Vec3 ground = new Vec3(at.x, Math.abs(top - where.y) < 8 ? top : where.y, at.z);
				lightning(level, ground, player);
				Damage.area(level, ground, 2.6, player, Hit.melee(blow).ignoringIFrames().knockback(0), Gear.enemies(player));
			});
		}
	}

	// The weather

	private static void weather(ServerPlayer player) {
		Config config = Config.get();
		if (!config.mjolnirWeather) {
			ActionBar.flash(player, Txt.of("&7The sky is not Mjolnir's today"), 30);
			return;
		}
		MjolnirRules.State state = Mjolnir.state();
		long wait = MjolnirRules.weatherWaitSeconds(Mjolnir.now(), state.weatherAt, Math.round(config.mjolnirWeatherMinutes * 60_000)) ;
		if (wait > 0 && !Tester.isActive(player)) {
			ActionBar.flash(player, Txt.of("&cThe sky answers again in " + Txt.time(wait)), 50);
			return;
		}
		ServerLevel level = player.level();
		boolean calling = !level.isThundering();
		boolean real = level.dimension() == Level.OVERWORLD;
		state.weatherAt = Mjolnir.now();
		Mjolnir.changed();
		if (real) {
			WeatherData weather = level.getWeatherData();
			weather.setClearWeatherTime(calling ? 0 : 6000);
			weather.setRaining(calling);
			weather.setThundering(calling);
			weather.setRainTime(calling ? 6000 : 0);
			weather.setThunderTime(calling ? 6000 : 0);
			weather.setDirty();
			Txt.broadcast("&7" + player.getPlainTextName() + (calling ? " called the thunder." : " sent the thunder away."));
		} else {
			// In a copy the sky is a picture, so only the people in it see the change.
			for (ServerPlayer other : level.players()) {
				other.connection.send(new ClientboundGameEventPacket(ClientboundGameEventPacket.RAIN_LEVEL_CHANGE, calling ? 1f : 0f));
				other.connection.send(new ClientboundGameEventPacket(ClientboundGameEventPacket.THUNDER_LEVEL_CHANGE, calling ? 1f : 0f));
			}
		}
		lightning(level, player.position(), player);
	}

	// Lightning

	/** A bolt from high up with a branch, a flash, a scorch on the ground and thunder in two layers. It sets nothing alight unless the config says so. */
	public static void lightning(ServerLevel level, Vec3 at, @Nullable ServerPlayer owner) {
		double sway = level.getRandom().nextDouble() * 4 - 2;
		Vec3 top = at.add(sway, 26, level.getRandom().nextDouble() * 4 - 2);
		Fx.bolt(level, top, at, STORM, 8);
		Vec3 fork = at.add(top.subtract(at).scale(0.4 + level.getRandom().nextDouble() * 0.2));
		Fx.bolt(level, fork, fork.add(level.getRandom().nextDouble() * 8 - 4, -(fork.y - at.y) * 0.5, level.getRandom().nextDouble() * 8 - 4), STORM, 6);
		Fx.impact(level, at.add(0, 0.05, 0), 1.1, STORM);
		Fx.crack(level, at.add(0, 0.02, 0), 2, SCORCH, 80);
		Sfx.burst(level, at.add(0, 0.2, 0), ParticleTypes.ELECTRIC_SPARK, 30, 0.35);
		Sfx.play(level, at, SoundEvents.LIGHTNING_BOLT_IMPACT, 1.1f, 0.9f);
		Sfx.play(level, at, SoundEvents.LIGHTNING_BOLT_THUNDER, 3f, 0.6f);
		Tasks.later(8, () -> Sfx.play(level, at, SoundEvents.LIGHTNING_BOLT_THUNDER, 1.4f, 0.45f));
		if (Config.get().mjolnirBlockFire) {
			BlockPos above = BlockPos.containing(at);
			if (level.getBlockState(above).isAir() && Blocks.FIRE.defaultBlockState().canSurvive(level, above)) {
				level.setBlockAndUpdate(above, Blocks.FIRE.defaultBlockState());
			}
		}
	}

	private static Vec3 middle(LivingEntity entity) {
		return entity.position().add(0, entity.getBbHeight() * 0.5, 0);
	}

	/** Whether the hammer is out on a throw. */
	/** What the hammer thinks it is doing in this hand, for a test or a log to print. */
	static String state(ServerPlayer player) {
		Run run = RUNS.peek(player.getUUID());
		return run == null ? "no run" : "pressed at " + run.pressAt + ", asked at " + run.askedAt + ", spent " + run.spent + ", flying " + run.flying + ", thrown " + (run.thrown != null) + ", charge " + Math.round(run.charge);
	}

	static boolean out(ServerPlayer player) {
		Run run = RUNS.peek(player.getUUID());
		return run != null && run.thrown != null;
	}

	static boolean flying(ServerPlayer player) {
		Run run = RUNS.peek(player.getUUID());
		return run != null && run.flying;
	}

	/** The storm charge, or the full meter for somebody who has not used it yet. */
	static double charge(ServerPlayer player) {
		Run run = RUNS.peek(player.getUUID());
		return run == null ? Config.get().mjolnirChargeMax : run.charge;
	}

	static Vec3 heading(ServerPlayer player) {
		Run run = RUNS.peek(player.getUUID());
		return run == null ? Vec3.ZERO : run.dir;
	}
}
