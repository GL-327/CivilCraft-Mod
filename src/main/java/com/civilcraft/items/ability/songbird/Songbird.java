package com.civilcraft.items.ability.songbird;

import com.civilcraft.core.Ids;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.Tester;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.hud.ActionBar;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.Maces;
import com.civilcraft.items.ability.slayer.PlayerState;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.stats.damage.Strike;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Shockwave;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Wave;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.ThreadLocalRandom;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The Songbird's Requiem. Crouch in the air with it and you fall faster and a slam hits far harder for every block. A crouched
 * fall that hits nothing takes the holder's health with it. Use throws the holder up and that fall is a crouched one too. A kill
 * makes it whistle. The numbers are in {@link Slam} and the config.
 */
public final class Songbird {
	public static final String MACE = "songbirds_requiem";
	/** The whistle, in the pack as civilcraft:songbird.whistle with six takes (tools/songbird_whistle.py). */
	public static final SoundEvent WHISTLE = SoundEvent.createVariableRangeEvent(Ids.of("songbird.whistle"));
	/** How far a sound is sent. Anybody further than this from the killer hears the victim's end of it only if they are near that. */
	private static final double HEARD = 16;
	private static final int SEA = 0xE9DFC0;
	private static final int SOUR = 0xB4535B;
	/** Ticks a launch is given to leave the ground before the next landing counts. */
	private static final int LAUNCH_GRACE = 12;

	private static final class Fall {
		/** Crouched at some point in this fall, or thrown up by the launch. */
		boolean crouched;
		boolean launched;
		boolean smashed;
		boolean sawAir;
		long launchedAt;
		long coolUntil;
		Vec3 last;
	}

	private static final PlayerState<Fall> FALLS = PlayerState.of(Fall::new);
	private static boolean ready;
	private static int whistles;
	private static @Nullable UUID lastWhistled;

	private Songbird() {
	}

	public static void init() {
		if (ready) {
			return;
		}
		ready = true;
		Maces.init();
		DamageEvents.BEFORE_HIT.register(Songbird::onStrike);
		ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> {
			if (entity instanceof ServerPlayer player && source.is(DamageTypeTags.IS_FALL)) {
				landed(player, amount);
			}
			return true;
		});
		DamageEvents.MOB_KILLED.register((killer, mob, profile, shares) -> whistle(killer, mob));
		DamageEvents.PLAYER_KILLED.register((victim, killer, cause) -> whistle(killer instanceof ServerPlayer player ? player : null, victim));
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(1, Songbird::tick));
	}

	/** How many times it has whistled since the server started. */
	public static int whistles() {
		return whistles;
	}

	/** Whether the player's fall is being counted as a crouched one right now. */
	public static boolean crouchedFall(ServerPlayer player) {
		Fall fall = FALLS.peek(player.getUUID());
		return fall != null && (fall.crouched || fall.launched);
	}

	private static boolean holds(ServerPlayer player) {
		return MACE.equals(CustomItems.idOf(player.getMainHandItem()));
	}

	private static boolean on() {
		return Config.get().songbird;
	}

	// the fall

	private static void tick() {
		for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
			Fall fall = FALLS.peek(player.getUUID());
			boolean holding = holds(player);
			if (fall == null && !holding) {
				continue;
			}
			if (fall == null) {
				fall = FALLS.get(player);
				fall.last = player.position();
			}
			follow(player, fall, holding && on());
			if (!holding && !fall.crouched && !fall.launched && player.onGround()) {
				FALLS.remove(player.getUUID());
			}
		}
	}

	private static void follow(ServerPlayer player, Fall fall, boolean active) {
		Vec3 pos = player.position();
		Vec3 step = fall.last == null ? Vec3.ZERO : pos.subtract(fall.last);
		fall.last = pos;
		boolean hindered = player.isInWater() || player.isInLava() || player.onClimbable() || player.isFallFlying() || player.isPassenger()
			|| player.getAbilities().flying || player.hasEffect(MobEffects.SLOW_FALLING) || player.hasEffect(MobEffects.LEVITATION);
		boolean air = !player.onGround() && !hindered;
		if (air && !fall.sawAir) {
			fall.smashed = false;
		}
		fall.sawAir |= air;
		if (!air && fall.sawAir || fall.launched && !fall.sawAir && Tasks.tick() - fall.launchedAt > LAUNCH_GRACE * 8) {
			// The ground, water or a ladder took it, or a launch never left the ground: the fall is over, one way or the other.
			end(fall);
		}
		if (!active) {
			return;
		}
		Config config = Config.get();
		if (!Slam.diving(air, player.isShiftKeyDown(), step.y, hindered)) {
			return;
		}
		fall.crouched = true;
		double now = Slam.dive(step.y, config.songbirdDiveSpeed / 20);
		if (now != step.y) {
			Vec3 motion = new Vec3(step.x, now, step.z);
			player.setDeltaMovement(motion);
			player.connection.send(new ClientboundSetEntityMotionPacket(player));
		}
		cue(player, fall, config);
	}

	private static void end(Fall fall) {
		fall.crouched = false;
		fall.launched = false;
		fall.smashed = false;
		fall.sawAir = false;
	}

	/** What the holder sees and hears while falling crouched: how far, what the hit is worth and, past the line, a warning. */
	private static void cue(ServerPlayer player, Fall fall, Config config) {
		double fallen = player.fallDistance;
		if (player.tickCount % 2 == 0) {
			double percent = Slam.crouchedPercent(fallen, Maces.LEAST_FALL, Maces.PERCENT_A_BLOCK, config.songbirdSmashMultiplier, config.songbirdSmashMost);
			boolean danger = Slam.missShare(fallen, config.songbirdMissGrace, config.songbirdMissLethal) >= 1;
			ActionBar.flash(player, Txt.of((danger ? "&c" : "&e") + Math.round(fallen) + " blocks  &7+" + Math.round(percent) + "% on a hit"
				+ (danger ? "  &cA miss kills you" : "")), 6);
		}
		if (player.tickCount % 4 == 0) {
			Notes.stream(player.level(), player.position().add(0, player.getBbHeight() * 0.8, 0), 1.2);
		}
	}

	/** A hit with the Requiem that lands: the crouched slam is worth more than a plain one, and it is a hit, not a miss. */
	private static void onStrike(Strike strike) {
		ServerPlayer player = strike.player();
		if (player == null || !on() || strike.kind() != Hit.Kind.MELEE || strike.source() == null || strike.source().getDirectEntity() != player || !holds(player)) {
			return;
		}
		Fall fall = FALLS.get(player);
		double fallen = player.fallDistance;
		if (fallen < Maces.LEAST_FALL) {
			return;
		}
		boolean crouched = fall.crouched || fall.launched;
		if (crouched) {
			Config config = Config.get();
			double mine = Slam.crouchedPercent(fallen, Maces.LEAST_FALL, Maces.PERCENT_A_BLOCK, config.songbirdSmashMultiplier, config.songbirdSmashMost);
			// Every mace already adds its plain bonus. The Requiem makes up the rest.
			strike.addPercent(Math.max(0, mine - Maces.bonusPercent(fallen)));
		}
		strike.onLand(() -> slam(player, strike.victim().position(), fallen, crouched));
	}

	private static void slam(ServerPlayer player, Vec3 at, double fallen, boolean crouched) {
		Fall fall = FALLS.get(player);
		end(fall);
		fall.smashed = true;
		if (crouched) {
			ServerLevel level = player.level();
			double power = Math.min(3, 0.8 + fallen / 8);
			Notes.ring(level, at.add(0, 0.2, 0), 1.6 + power, 9, 1.6);
			Fx.impact(level, at, power, SEA);
			Shockwave.ring(level, at, 3 + power, Shockwave.Options.DEFAULT);
			Sfx.play(level, at, SoundEvents.MACE_SMASH_GROUND_HEAVY, 1.2f, 0.8f);
		}
	}

	/** The fall damage is about to land. If it was a crouched fall and nothing was struck, the ground takes the rest. */
	private static void landed(ServerPlayer player, float vanilla) {
		Fall fall = FALLS.peek(player.getUUID());
		if (fall == null || !(fall.crouched || fall.launched) || fall.smashed || !on() || player.isCreative() || player.isSpectator()) {
			return;
		}
		Config config = Config.get();
		double fallen = player.fallDistance;
		double share = Slam.missShare(fallen, config.songbirdMissGrace, config.songbirdMissLethal) * Slam.landingShare(vanilla, fallen);
		end(fall);
		if (share > 0) {
			// Not inside the damage event that is still being decided.
			Tasks.later(1, () -> missed(player, share));
		}
	}

	private static void missed(ServerPlayer player, double share) {
		if (!player.isAlive()) {
			return;
		}
		ServerLevel level = player.level();
		Vec3 at = player.position();
		Damage.deal(player, null, Hit.trueDamage(share * Vitals.maxHp(player)).ignoringIFrames());
		ActionBar.flash(player, Txt.of("&cYou missed. The ground takes the rest."), 50);
		Sfx.play(level, at, SoundEvents.ANVIL_LAND, 1.3f, 0.55f);
		Sfx.play(level, at, SoundEvents.PLAYER_BIG_FALL, 1.2f, 0.6f);
		Sfx.play(level, at, SoundEvents.WARDEN_SONIC_BOOM, 0.5f, 1.6f);
		Wave.ring(level, at.add(0, 0.15, 0), 3.5, SOUR, 14);
		Fx.impact(level, at, 1.6, SOUR);
		Notes.missed(level, at);
	}

	// use

	/** Throws the holder up. The fall that follows is a crouched one whether they crouch or not. */
	public static boolean launch(AbilityUse use) {
		ServerPlayer player = use.player();
		Config config = Config.get();
		if (!config.songbird) {
			ActionBar.flash(player, Txt.of("&7The Requiem is quiet today"), 30);
			return false;
		}
		Fall fall = FALLS.get(player);
		long now = Tasks.tick();
		if (fall.coolUntil > now && !Tester.isActive(player)) {
			ActionBar.flash(player, Txt.of("&7Again in " + Math.max(1, Math.round((fall.coolUntil - now) / 20.0)) + "s"), 20);
			return false;
		}
		if (player.isPassenger() || player.isFallFlying()) {
			return false;
		}
		fall.coolUntil = now + Math.round(config.songbirdLaunchCooldown * 20);
		fall.launched = true;
		fall.smashed = false;
		fall.sawAir = false;
		fall.launchedAt = now;
		fall.last = player.position();
		player.resetFallDistance();
		player.getCooldowns().addCooldown(player.getMainHandItem(), (int) Math.round(config.songbirdLaunchCooldown * 20));
		double speed = Slam.launchSpeed(config.songbirdLaunchHeight);
		Vec3 motion = player.getDeltaMovement();
		player.setDeltaMovement(motion.x, speed, motion.z);
		player.connection.send(new ClientboundSetEntityMotionPacket(player));
		ServerLevel level = player.level();
		Vec3 at = player.position();
		Notes.ring(level, at.add(0, 0.1, 0), 2.2, 10, 2.6);
		Wave.ring(level, at.add(0, 0.1, 0), 2.6, SEA, 12);
		Sfx.play(level, at, SoundEvents.NOTE_BLOCK_FLUTE.value(), 0.6f, 0.7f);
		Sfx.play(level, at, SoundEvents.BREEZE_JUMP, 1f, 0.8f);
		// A note for every couple of ticks on the way up, until the top.
		for (int t = 3; t < 60; t += 2 + ThreadLocalRandom.current().nextInt(2)) {
			Tasks.later(t, () -> {
				if (player.isAlive() && !player.onGround() && player.getDeltaMovement().y > 0) {
					Notes.stream(player.level(), player.position().add(0, 0.2, 0), 0.5);
				}
			});
		}
		return true;
	}

	// the whistle

	/** A kill with the Requiem in hand. Players and mobs alike, once for each. */
	private static void whistle(@Nullable ServerPlayer killer, LivingEntity victim) {
		if (killer == null || !on() || !holds(killer) || victim.getUUID().equals(lastWhistled)) {
			return;
		}
		lastWhistled = victim.getUUID();
		whistles++;
		ServerLevel level = victim.level() instanceof ServerLevel l ? l : null;
		if (level == null) {
			return;
		}
		float pitch = 0.97f + ThreadLocalRandom.current().nextFloat() * 0.06f;
		Vec3 there = victim.position().add(0, victim.getBbHeight() * 0.5, 0);
		sing(level, there, pitch);
		if (killer.level() == level && killer.position().distanceTo(there) > HEARD * 0.75) {
			sing(level, killer.position(), pitch);
		}
	}

	/** Plays it to everybody within hearing. Bedrock cannot take the file, so it gets the nearest sound of the game, lower. */
	private static void sing(ServerLevel level, Vec3 at, float pitch) {
		List<ServerPlayer> near = level.players().stream().filter(p -> p.position().distanceToSqr(at) <= HEARD * HEARD).toList();
		for (ServerPlayer player : near) {
			if (Viewers.bedrock(player)) {
				Sfx.playTo(player, SoundEvents.NOTE_BLOCK_FLUTE.value(), 1f, 0.7f);
			} else {
				Sfx.playTo(player, WHISTLE, 1f, pitch);
			}
		}
		Sfx.burst(level, at.add(0, 0.3, 0), ParticleTypes.NOTE, 3, 0.2);
	}

	/** Test help: the held item is the Requiem. */
	public static boolean is(ItemStack stack) {
		return MACE.equals(CustomItems.idOf(stack));
	}
}
