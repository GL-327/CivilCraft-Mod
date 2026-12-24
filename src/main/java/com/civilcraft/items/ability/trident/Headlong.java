package com.civilcraft.items.ability.trident;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.Tester;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.hud.ActionBar;
import com.civilcraft.core.text.Txt;
import com.civilcraft.drius.Drius;
import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.items.ability.slayer.PlayerState;
import com.civilcraft.mixin.gather.LivingUseAccessor;
import com.civilcraft.stats.Mana;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Shockwave;
import com.civilcraft.vfx.Vfx;
import com.civilcraft.vfx.Wave;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Hold use with the trident and it goes where it was pointing, with its holder behind it. The line is fixed when the run
 * starts, the speed climbs for as long as the button is held and so does the mana it takes. The numbers are in {@link TideRun}.
 */
public final class Headlong {
	public static final String TRIDENT = "poseidons_trident";
	static final int SEA = 0x3FC7C0;
	static final int FOAM = 0xDDFBF4;

	/** The living entity flag that makes a client draw somebody spinning with a trident out in front. */
	private static final int SPIN_FLAG = 4;
	private static final int REST_TICKS = 20;
	/** With no word from the button for this long it has come up, and the next press starts a new run. */
	private static final int RELEASED_TICKS = 8;
	/** Ticks a run gets to leave the ground before anything can stop it. */
	private static final int GRACE_TICKS = 5;
	private static final double RAM_WIDTH = 1.3;
	/** With unloaded land this many ticks ahead the run holds back, so nobody is carried into a hole in the world. */
	private static final int LOOK_AHEAD = 14;
	private static final double HELD_BACK = 1.2;
	/** Blocks a second at which the run breaks into a faster stage, with a ring and a note. */
	private static final double[] STAGES = {30, 50, 75};

	private static final class Run {
		boolean flying;
		ServerLevel level;
		Vec3 dir = Vec3.ZERO;
		Vec3 last = Vec3.ZERO;
		int age;
		double wound;
		double speed;
		int stuck;
		int stage;
		/** How tired the holder is. It climbs in flight and eases off at half the rate, so short hops add up. */
		double strain;
		long restUntil;
		/** When the button was last heard from. A client that holds it down asks again every few ticks. */
		long askedAt = Long.MIN_VALUE / 2;
		boolean spent;
		final Set<UUID> struck = new HashSet<>();
		@Nullable Scene ribbon;
	}

	private static final PlayerState<Run> RUNS = PlayerState.of(Run::new, run -> {
		if (run.ribbon != null) {
			run.ribbon.stop();
		}
	});
	private static boolean ready;

	private Headlong() {
	}

	public static void init() {
		if (ready) {
			return;
		}
		ready = true;
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(1, Headlong::tick));
	}

	/** Whether the player is being carried by the trident right now. */
	public static boolean flying(ServerPlayer player) {
		Run run = RUNS.peek(player.getUUID());
		return run != null && run.flying;
	}

	public static boolean start(AbilityUse use) {
		ServerPlayer player = use.player();
		if (!Config.get().tridentFlight) {
			ActionBar.flash(player, Txt.of("&7The trident stays where it is today"), 30);
			return false;
		}
		Run run = RUNS.get(player);
		long now = Tasks.tick();
		run.spent &= now - run.askedAt < RELEASED_TICKS;
		run.askedAt = now;
		if (run.spent) {
			// Still the press that flew the last run. Landing must not throw anybody off again.
			return false;
		}
		if (run.flying || player.isPassenger() || run.restUntil > now && !Tester.isActive(player)) {
			return false;
		}
		if (Mana.current(player) < cost(run, false) * 10) {
			ActionBar.flash(player, Txt.of("&cNot enough mana"), 20);
			return false;
		}
		player.startUsingItem(InteractionHand.MAIN_HAND);
		run.flying = true;
		run.level = player.level();
		run.dir = player.getLookAngle().normalize();
		run.last = player.position();
		run.age = 0;
		run.wound = 0;
		run.speed = 0;
		run.stuck = 0;
		run.stage = 0;
		run.struck.clear();
		run.ribbon = Vfx.trail(player, SEA, 0.9, 20 * 30);
		spin(player, true);
		Vec3 at = player.position();
		Sfx.play(run.level, at, SoundEvents.TRIDENT_RIPTIDE_1.value(), 1f, 0.9f);
		Sfx.play(run.level, at, SoundEvents.PLAYER_SPLASH_HIGH_SPEED, 0.8f, 0.8f);
		Wave.ring(run.level, at.add(0, 0.15, 0), 2.6, SEA, 12);
		Sfx.burst(run.level, at.add(0, 0.4, 0), ParticleTypes.SPLASH, 40, 0.3);
		return true;
	}

	private static double cost(Run run, boolean wet) {
		Config config = Config.get();
		return TideRun.drain(run.strain, config.tridentManaPerSecond, config.tridentManaDoubling * (wet ? TideRun.WET : 1));
	}

	private static void tick() {
		for (UUID id : RUNS.ids()) {
			ServerPlayer player = Tasks.server().getPlayerList().getPlayer(id);
			Run run = RUNS.peek(id);
			if (player == null || run == null) {
				RUNS.remove(id);
			} else if (run.flying) {
				fly(player, run);
			} else {
				run.strain -= 0.5;
				if (run.strain <= 0 && Tasks.tick() - Math.max(run.restUntil, run.askedAt) > RELEASED_TICKS) {
					RUNS.remove(id);
				}
			}
		}
	}

	private static void fly(ServerPlayer player, Run run) {
		if (player.level() != run.level || player.isPassenger() || Drius.locked(player) || !Config.get().tridentFlight) {
			end(player, run);
			return;
		}
		player.resetFallDistance();
		if (!Abilities.holding(player) || !TRIDENT.equals(CustomItems.idOf(player.getMainHandItem()))) {
			letGo(player, run);
			return;
		}
		Vec3 pos = player.position();
		ram(player, run, pos);
		double gained = pos.subtract(run.last).dot(run.dir);
		run.last = pos;
		run.stuck = run.age > GRACE_TICKS && gained < run.speed * 0.2 ? run.stuck + 1 : 0;
		if (run.stuck >= 3) {
			land(player, run, middle(player));
			return;
		}
		boolean wet = player.isInWaterOrRain();
		if (!Mana.spend(player, cost(run, wet))) {
			ActionBar.flash(player, Txt.of("&cOut of mana"), 30);
			Sfx.play(run.level, pos, SoundEvents.TRIDENT_HIT_GROUND, 0.9f, 0.6f);
			letGo(player, run);
			return;
		}
		run.age++;
		run.strain++;
		run.wound += wet ? TideRun.WET : 1;
		double want = TideRun.speed(run.wound, Config.get().tridentTopSpeed / 20);
		if (!clearAhead(run, pos, want)) {
			// The land has not arrived yet. Ease down and wait for it.
			want = Math.max(HELD_BACK, run.speed * 0.8);
			run.wound = Math.max(0, run.wound - 3);
		}
		run.speed = want;
		Vec3 body = middle(player);
		BlockHitResult wall = run.age <= GRACE_TICKS ? null : run.level.clip(new ClipContext(body, body.add(run.dir.scale(run.speed + 0.6)),
			ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
		if (wall != null && wall.getType() == HitResult.Type.BLOCK) {
			land(player, run, wall.getLocation());
			return;
		}
		send(player, run.dir.scale(run.speed));
		show(player, run, body, wet);
	}

	/** Whether the world is there far enough ahead, inside its border. */
	private static boolean clearAhead(Run run, Vec3 pos, double speed) {
		BlockPos ahead = BlockPos.containing(pos.add(run.dir.scale(speed * LOOK_AHEAD)));
		return run.level.hasChunkAt(ahead) && run.level.getWorldBorder().isWithinBounds(ahead);
	}

	private static Vec3 middle(ServerPlayer player) {
		return player.position().add(0, player.getBbHeight() * 0.5, 0);
	}

	/** Everyone the trident goes past is struck once. */
	private static void ram(ServerPlayer player, Run run, Vec3 pos) {
		if (run.age < 2) {
			return;
		}
		Vec3 up = new Vec3(0, player.getBbHeight() * 0.5, 0);
		for (LivingEntity hit : Gear.along(player, run.last.add(up), pos.add(up), RAM_WIDTH)) {
			if (!run.struck.add(hit.getUUID())) {
				continue;
			}
			Damage.deal(hit, player, Hit.melee(Damage.meleeBase(player) * TideRun.ram(run.speed)).ignoringIFrames().knockback(0));
			Vec3 at = hit.position().add(0, hit.getBbHeight() * 0.5, 0);
			Vfx.hit(run.level, at, Math.min(1.6, 0.6 + run.speed * 0.25), SEA);
			Sfx.burst(run.level, at, ParticleTypes.SPLASH, 24, 0.25);
			Sfx.play(run.level, at, SoundEvents.TRIDENT_HIT, 1f, 0.9f);
			if (!Gear.resistsControl(hit)) {
				hit.push(run.dir.x * 0.6, 0.45, run.dir.z * 0.6);
			}
		}
	}

	/** The button came up or the mana ran out: the way it was going is kept and the rest is up to the ground. */
	private static void letGo(ServerPlayer player, Run run) {
		send(player, run.dir.scale(Math.min(run.speed, 1.6)));
		Sfx.play(player.level(), player.position(), SoundEvents.TRIDENT_RETURN, 0.9f, 0.8f);
		end(player, run);
	}

	/** The run met something. The sea it was dragging arrives a moment later and breaks the fall. */
	private static void land(ServerPlayer player, Run run, Vec3 at) {
		double speed = run.speed;
		ServerLevel level = run.level;
		send(player, new Vec3(-run.dir.x * 0.25, speed < TideRun.SOFT_SPEED ? 0 : 0.35, -run.dir.z * 0.25));
		end(player, run);
		for (int i = 1; i <= 15; i++) {
			Tasks.later(i, player::resetFallDistance);
		}
		Sfx.play(level, at, SoundEvents.PLAYER_SPLASH_HIGH_SPEED, 1.2f, 0.7f);
		Sfx.burst(level, at, ParticleTypes.SPLASH, 60, 0.5);
		if (speed < TideRun.SOFT_SPEED) {
			return;
		}
		double radius = TideRun.landingRadius(speed);
		Hit hit = Hit.melee(Damage.meleeBase(player) * TideRun.landing(speed)).ignoringIFrames().knockback(0);
		for (LivingEntity enemy : Gear.nearby(level, at, radius, Gear.enemies(player))) {
			Damage.deal(enemy, player, hit);
			if (!Gear.resistsControl(enemy)) {
				Vec3 away = enemy.position().subtract(at).multiply(1, 0, 1);
				Vec3 push = away.lengthSqr() < 0.01 ? Vec3.ZERO : away.normalize().scale(0.7);
				enemy.push(push.x, 0.55, push.z);
			}
		}
		Fx.impact(level, at, Math.min(3, speed * 0.6), SEA);
		Shockwave.ring(level, at, radius, Shockwave.Options.DEFAULT);
		Wave.dome(level, at, radius * 0.7, FOAM, 14);
		Sfx.play(level, at, SoundEvents.TRIDENT_RIPTIDE_3.value(), 1f, 0.6f);
		Sfx.play(level, at, SoundEvents.GENERIC_SPLASH, 1.4f, 0.5f);
		// A crown of water that goes up, hangs and comes down.
		for (int step = 0; step < 5; step++) {
			double height = Math.sin(Math.PI * (step + 1) / 6) * (1.5 + speed);
			double reach = radius * (0.35 + step * 0.14);
			Tasks.later(step * 2, () -> {
				Sfx.circle(level, at.add(0, height, 0), reach, ParticleTypes.SPLASH, 40);
				Sfx.circle(level, at.add(0, height * 0.6, 0), reach, ParticleTypes.FALLING_WATER, 24);
			});
		}
	}

	private static void end(ServerPlayer player, Run run) {
		run.flying = false;
		run.spent = true;
		run.askedAt = Tasks.tick();
		run.restUntil = Tasks.tick() + REST_TICKS;
		if (run.ribbon != null) {
			run.ribbon.stop();
			run.ribbon = null;
		}
		spin(player, false);
		if (Abilities.holding(player)) {
			player.stopUsingItem();
		}
		player.getCooldowns().addCooldown(player.getMainHandItem(), REST_TICKS);
	}

	private static void spin(ServerPlayer player, boolean on) {
		((LivingUseAccessor) player).civilcraft$setLivingFlag(SPIN_FLAG, on);
	}

	private static void send(ServerPlayer player, Vec3 speed) {
		player.setDeltaMovement(speed);
		player.connection.send(new ClientboundSetEntityMotionPacket(player));
	}

	/** Water thrown off either side in a twist, a ring each time the run breaks into a faster stage and the speed and cost above the bar. */
	private static void show(ServerPlayer player, Run run, Vec3 body, boolean wet) {
		double perSecond = run.speed * 20;
		Vec3 side = Math.abs(run.dir.y) > 0.95 ? new Vec3(1, 0, 0) : run.dir.cross(new Vec3(0, 1, 0)).normalize();
		Vec3 over = side.cross(run.dir).normalize();
		ParticleOptions drops = player.isInWater() ? ParticleTypes.BUBBLE : ParticleTypes.SPLASH;
		for (int arm = 0; arm < 3; arm++) {
			double turn = run.age * 0.7 + arm * Math.PI * 2 / 3;
			Vec3 at = body.add(side.scale(Math.cos(turn) * 0.9)).add(over.scale(Math.sin(turn) * 0.9)).add(run.dir.scale(-0.4));
			run.level.sendParticles(drops, at.x, at.y, at.z, 3, 0.05, 0.05, 0.05, 0.02);
			run.level.sendParticles(ParticleTypes.FALLING_WATER, at.x, at.y, at.z, 1, 0, 0, 0, 0);
		}
		if (run.stage < STAGES.length && perSecond >= STAGES[run.stage]) {
			run.stage++;
			breakThrough(run, body, 1.6 + run.stage * 0.7);
			Sfx.play(run.level, body, (run.stage == 1 ? SoundEvents.TRIDENT_RIPTIDE_2 : SoundEvents.TRIDENT_RIPTIDE_3).value(), 1f, 0.9f + run.stage * 0.12f);
		} else if (run.age % 9 == 0) {
			Sfx.play(run.level, body, SoundEvents.PLAYER_SPLASH_HIGH_SPEED, 0.35f, (float) Math.min(2, 0.9 + run.speed * 0.2));
		}
		if (run.age % 2 == 0) {
			String mana = Txt.num(Math.round(cost(run, wet) * 20));
			ActionBar.flash(player, Txt.of("&b" + Math.round(perSecond) + " blocks a second  " + (perSecond > STAGES[2] ? "&c" : "&9") + "-" + mana + " mana a second"), 6);
		}
	}

	/** A hoop of foam left hanging across the line of flight. */
	private static void breakThrough(Run run, Vec3 at, double radius) {
		Scene scene = Scene.at(run.level, at).budget(SceneVfx.Kind.COSMETIC, 2);
		ItemDisplayElement hoop = scene.add(Displays.fullBright(Displays.item(Fx.stack("ring_clean", FOAM), hoop(run.dir, 0.4))));
		ItemDisplayElement rim = scene.add(Displays.fullBright(Displays.item(Fx.stack("ring_double", SEA), hoop(run.dir, 0.3))));
		scene.at(1, () -> {
			scene.tween(hoop, hoop(run.dir, radius * 2), 4);
			scene.tween(rim, hoop(run.dir, radius * 2.6), 7);
		});
		scene.at(6, () -> scene.tween(hoop, hoop(run.dir, 0.02), 5));
		scene.at(8, () -> scene.tween(rim, hoop(run.dir, 0.02), 5));
		scene.lifetime(14).start();
	}

	private static Xf hoop(Vec3 dir, double size) {
		return Xf.at(0, 0, 0).aim(dir.x, dir.y, dir.z).scale((float) size);
	}
}
