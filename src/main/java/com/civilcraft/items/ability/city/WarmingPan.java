package com.civilcraft.items.ability.city;

import com.civilcraft.bedrock.Platform;
import com.civilcraft.items.Abilities;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.slayer.PlayerState;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.stats.damage.Strike;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Terrain;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Warming Pan: it rings on whatever it hits, and over a small fire it makes breakfast for whoever is left in peace for three seconds. */
final class WarmingPan extends Act {
	private static final int IRON = 0xC9CDD6;
	private static final int FLAME = 0xFFA53C;
	/** Half notes up from the lowest bell. Six hits play them once through. */
	private static final int[] TUNE = {8, 12, 15, 20, 15, 12};
	private static final PlayerState<int[]> NOTE = PlayerState.of(() -> new int[1]);

	private static final float SIZE = 1.25f;
	/** The bottom of the pan over the ground. The bacon lies a little to the side of the egg. */
	private static final double PAN = 0.49 * SIZE;
	private static final double BESIDE = 0.11;
	private static final double AWAY = 1.5;
	private static final int[] ROUND = {0, 45, -45, 90, -90, 180};
	private static final int POPS = 6;
	private static final int WAITS = 40;
	/** Who sits on the ground has their feet, as the game counts them, this far down in it. */
	private static final double SUNK = 0.58;

	private final AbilityUse use;
	private final Vec3 stood;
	private final Vec3 fire;
	private final float yaw;
	private final Vec3 inPan;
	private final Away pan;
	private final Scene scene;
	private final ItemDisplayElement hearth;
	private @Nullable ItemDisplayElement bacon;
	private @Nullable Seat seat;
	private int sat = -1;
	private boolean spoiled;

	private WarmingPan(AbilityUse use, Vec3 fire) {
		super(use.player());
		this.use = use;
		this.fire = fire;
		stood = owner.position();
		// The handle points at whoever cooks.
		yaw = (float) Math.toDegrees(Math.atan2(stood.x - fire.x, stood.z - fire.z));
		inPan = new Vec3(Math.cos(Math.toRadians(yaw)) * BESIDE, PAN, -Math.sin(Math.toRadians(yaw)) * BESIDE);
		pan = new Away(owner, use.stack());
		scene = Scene.at(level, fire).budget(SceneVfx.Kind.ESSENTIAL, 2).javaOnly();
		hearth = scene.add(Displays.viewRange(Parts.shaded("hearth", Xf.identity().rotY(yaw).scale(0.1f)), 1f));
		scene.at(1, () -> scene.tween(hearth, Xf.identity().rotY(yaw).scale(SIZE * 1.12f), 3));
		scene.at(4, () -> scene.tween(hearth, Xf.identity().rotY(yaw).scale(SIZE), 2));
		scene.start();
	}

	static void init() {
		DamageEvents.BEFORE_HIT.register(WarmingPan::onStrike);
		ServerLivingEntityEvents.AFTER_DAMAGE.register((entity, source, base, taken, blocked) -> {
			WarmingPan act = entity instanceof ServerPlayer player ? Act.of(player, WarmingPan.class) : null;
			if (act != null && (taken > 0 || blocked)) {
				act.spoiled = true;
			}
		});
	}

	private static void onStrike(Strike strike) {
		if (!Swings.with(strike, City.PAN)) {
			return;
		}
		ServerPlayer player = strike.player();
		LivingEntity victim = strike.victim();
		boolean full = Swings.full(strike, City.PAN);
		strike.onLand(() -> ring(player, victim, full));
	}

	private static void ring(ServerPlayer player, LivingEntity victim, boolean full) {
		ServerLevel level = player.level();
		int[] note = NOTE.get(player);
		float pitch = (float) Math.pow(2, (TUNE[note[0]++ % TUNE.length] - 12) / 12.0);
		Vec3 at = victim.position().add(0, victim.getBbHeight() * 0.7, 0);
		Sfx.play(level, at, SoundEvents.NOTE_BLOCK_BELL.value(), full ? 1.3f : 0.4f, pitch);
		Sfx.play(level, at, SoundEvents.ANVIL_LAND, full ? 0.22f : 0.08f, 1.9f);
		level.sendParticles(ParticleTypes.NOTE, at.x, at.y + 0.6, at.z, full ? 2 : 1, 0.3, 0.2, 0.3, 1);
		if (full) {
			Fx.ring(level, at, 1.6, IRON, 9, "ring_double");
			Fx.burst(level, at, 1.3, IRON, 4, 14, "note_quaver");
		}
	}

	static boolean sit(AbilityUse use) {
		ServerPlayer player = use.player();
		if (Act.of(player, WarmingPan.class) != null) {
			return false;
		}
		if (!player.onGround() || player.isPassenger() || player.isInWater()) {
			return City.refuse(player, "You need firm ground to sit on.");
		}
		Vec3 fire = place(player);
		if (fire == null) {
			return City.refuse(player, "There is no room for a fire here.");
		}
		new WarmingPan(use, fire).begin();
		Sfx.play(use.level(), fire, SoundEvents.FLINTANDSTEEL_USE, 0.9f, 1f);
		return true;
	}

	/** Level ground an arm's length away, in front of the player if there is some and beside them if not. */
	private static @Nullable Vec3 place(ServerPlayer player) {
		BlockPos.MutableBlockPos scratch = new BlockPos.MutableBlockPos();
		for (int turn : ROUND) {
			Vec3 to = player.position().add(Vec3.directionFromRotation(0, player.getYRot() + turn).scale(AWAY));
			double ground = Terrain.surface(player.level(), to.x, to.z, player.getY() + 0.01, 0, 1, scratch);
			Vec3 low = player.position().add(0, 0.3, 0), past = to.add(to.subtract(player.position()).scale(0.4)).add(0, 0.3, 0);
			if (Math.abs(ground - player.getY()) <= 0.55
				&& player.level().clip(new ClipContext(low, past, ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, player)).getType() == HitResult.Type.MISS) {
				return new Vec3(to.x, ground, to.z);
			}
		}
		return null;
	}

	@Override
	protected boolean step(int age) {
		burn(age);
		if (sat < 0) {
			if (spoiled || owner.position().distanceToSqr(stood) > 1) {
				return spoil("Breakfast is off.");
			}
			if (owner.isShiftKeyDown()) {
				// Whoever sneaks would get up at once, so it waits for the key to come up.
				if (age == POPS * 2) {
					City.tell(owner, "&fLet go of sneak to sit down.");
				}
				return age < WAITS || early();
			}
			return age < POPS || sitDown(age);
		}
		if (spoiled) {
			return spoil("Breakfast is off.");
		}
		if (seat == null || !seat.taken()) {
			return early();
		}
		int tick = age - sat;
		cook(tick);
		return tick < Breakfast.DONE || serve();
	}

	private boolean sitDown(int age) {
		double down = Platform.isBedrock(owner) ? 0.1 : SUNK;
		seat = Seat.take(owner, owner.position().add(0, -down, 0), false);
		if (seat == null) {
			return early();
		}
		sat = age;
		bacon = scene.add(Displays.viewRange(Displays.item(new ItemStack(Items.PORKCHOP), lies(0)), 0.8f));
		Sfx.play(level, stood, SoundEvents.ARMOR_EQUIP_LEATHER.value(), 0.7f, 0.9f);
		return true;
	}

	/** Where the bacon is, flat in the pan or turning in the air. */
	private Xf lies(int tick) {
		Breakfast.Bacon at = Breakfast.at(tick);
		Vec3 mouth = owner.getEyePosition().add(0, -0.25, 0).subtract(fire);
		Vec3 place = inPan.lerp(mouth, at.along()).add(0, at.up(), 0);
		return Xf.at(place).rotY(yaw).rotX((float) (90 + at.turn())).scale((float) (0.38 * (1 - at.along() * 0.6)));
	}

	private void burn(int age) {
		if (age % 3 == 0) {
			level.sendParticles(ParticleTypes.SMALL_FLAME, fire.x, fire.y + 0.2, fire.z, 3, 0.16, 0.06, 0.16, 0.005);
		}
		if (age % 7 == 0) {
			level.sendParticles(ParticleTypes.CAMPFIRE_COSY_SMOKE, fire.x, fire.y + 0.9, fire.z, 0, 0, 0.05, 0, 1);
		}
		if (age % 24 == 2) {
			Sfx.play(level, fire, SoundEvents.CAMPFIRE_CRACKLE, 1f, 1f);
		}
	}

	private void cook(int tick) {
		if (tick % 2 == 0 && bacon != null) {
			if (tick > 0) {
				scene.tween(bacon, lies(tick + 2), 2);
			}
			if (Breakfast.cooked(tick) && bacon.getItem().is(Items.PORKCHOP)) {
				bacon.setItem(new ItemStack(Items.COOKED_PORKCHOP));
			}
		}
		if (Breakfast.fries(tick) && tick % 6 == 2) {
			Sfx.play(level, fire, SoundEvents.FIRE_EXTINGUISH, 0.12f, 2f);
			level.sendParticles(ParticleTypes.SMOKE, fire.x, fire.y + PAN, fire.z, 2, 0.12, 0.02, 0.12, 0.01);
		}
		if (tick == Breakfast.TOSSED) {
			Sfx.play(level, fire, SoundEvents.PLAYER_ATTACK_WEAK, 0.7f, 1.6f);
			scene.tween(hearth, Xf.identity().rotY(yaw).scale(SIZE * 1.03f, SIZE * 0.9f, SIZE * 1.03f), 2);
		} else if (tick == Breakfast.TOSSED + 3) {
			scene.tween(hearth, Xf.identity().rotY(yaw).scale(SIZE), 3);
		} else if (tick == Breakfast.TURNED) {
			Sfx.play(level, fire, City.sound("block.slime_block.fall"), 0.4f, 1.5f);
		}
		if (tick % 20 == 0 && tick < Breakfast.DONE) {
			City.tell(owner, "&fBreakfast in &e" + Breakfast.seconds(tick) + "s");
		}
	}

	/** Always false: it is done. */
	private boolean serve() {
		Vec3 mouth = owner.getEyePosition();
		Damage.heal(owner, Vitals.maxHp(owner) * Breakfast.SHARE);
		Sfx.play(level, mouth, SoundEvents.GENERIC_EAT.value(), 0.8f, 1f);
		Sfx.play(level, mouth, SoundEvents.PLAYER_BURP, 0.5f, 1.1f);
		level.sendParticles(ParticleTypes.HEART, mouth.x, mouth.y + 0.4, mouth.z, 5, 0.4, 0.2, 0.4, 0.05);
		Fx.burst(level, mouth, 1.2, FLAME, 8, 16, "mote");
		City.tell(owner, "&aThat was good.");
		return false;
	}

	private boolean spoil(String why) {
		level.sendParticles(ParticleTypes.LARGE_SMOKE, fire.x, fire.y + 0.7, fire.z, 10, 0.2, 0.2, 0.2, 0.03);
		Sfx.play(level, fire, SoundEvents.FIRE_EXTINGUISH, 0.7f, 1f);
		return City.refuse(owner, why);
	}

	/** Nobody hit them, they only did not wait. That is no reason to go hungry for long. */
	private boolean early() {
		Abilities.capCooldown(owner, use.stack(), use.item(), use.ability(), 4);
		return City.refuse(owner, "You got up before it was done.");
	}

	@Override
	protected void end(boolean cut) {
		if (seat != null) {
			seat.leave();
		}
		pan.back();
		if (cut || scene.isEnded()) {
			scene.stop();
			return;
		}
		if (bacon != null) {
			scene.remove(bacon);
		}
		scene.tween(hearth, Xf.identity().rotY(yaw).scale(0.02f), 5);
		scene.lifetime(scene.age() + 6);
	}
}
