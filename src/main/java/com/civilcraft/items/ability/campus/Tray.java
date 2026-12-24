package com.civilcraft.items.ability.campus;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.city.Seat;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Xf;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LevelEvent;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Canteen Tray: sit down on it and it slides. It gathers speed downhill, loses it uphill and hardly slows down at all on snow and ice. */
final class Tray extends Ride {
	private static final double PUSH = 0.6;
	private static final double FASTEST = 1.35;
	private static final double SLOWEST = 0.06;
	private static final int LONGEST = 20 * 60;
	/** Degrees it turns in a tick towards where its rider looks. */
	private static final float TURNS = 5;
	/** They sit on the tray itself and not on a chair that is not there. */
	private static final double LOW = 0.5;
	private double best;
	private double far;
	private Vec3 last;

	private Tray(ServerPlayer owner, Entity carrier, Seat seat, Vec3 at) {
		super(owner, carrier, seat, at, 0.14, 0.16);
		speed = PUSH;
		last = at;
		part("tray", Xf.identity());
		scene.start();
	}

	static boolean sit(AbilityUse use) {
		ServerPlayer player = use.player();
		if (Act.of(player, Ride.class) != null || player.isPassenger()) {
			return false;
		}
		Vec3 at = start(player);
		if (at == null) {
			return City.refuse(player, "Stand on the ground first.");
		}
		if (use.level().getFluidState(player.blockPosition()).is(FluidTags.WATER)) {
			return City.refuse(player, "It does not float. It was tried.");
		}
		Seat seat = Seat.take(player, at.add(0, 0.16, 0), true);
		Entity carrier = seat == null ? null : Seat.carrier(use.level(), at, false);
		if (carrier == null) {
			if (seat != null) {
				seat.leave();
			}
			return City.refuse(player, "There is no room to sit down here.");
		}
		new Tray(player, carrier, seat.low(LOW), at).begin();
		Sfx.play(use.level(), at, SoundEvents.ARMOR_EQUIP_CHAIN.value(), 0.9f, 1.5f);
		City.tell(player, "&fHold on. &7Look where you want to go and sneak to get off.");
		return true;
	}

	@Override
	boolean drive(int age, BlockState under) {
		heading = Mth.approachDegrees(heading, owner.getYRot(), flies() ? 1.5f : TURNS);
		far += Math.hypot(at.x - last.x, at.z - last.z);
		last = at;
		best = Math.max(best, speed);
		if (flies()) {
			return age < LONGEST;
		}
		if (under.getFluidState().is(FluidTags.WATER)) {
			speed *= 0.6;
		} else {
			// Half of what it goes down on comes back as speed, and a little more is asked for on the way up.
			speed += drop > 0 ? drop * 0.11 : drop * 0.13;
			speed *= slides(under);
		}
		speed = Math.clamp(speed, 0, FASTEST);
		spray(age, under);
		return speed >= SLOWEST && age < LONGEST;
	}

	/** What is left of the speed after a tick on this. */
	static double slides(BlockState under) {
		if (under.is(BlockTags.ICE)) {
			return 0.999;
		}
		if (under.is(BlockTags.SNOW)) {
			return 0.996;
		}
		if (under.is(BlockTags.SAND) || under.is(BlockTags.DIRT) || under.is(BlockTags.LEAVES)) {
			return 0.984;
		}
		return 0.972;
	}

	private void spray(int age, BlockState under) {
		if (under.isAir() || speed < 0.2) {
			return;
		}
		int many = (int) (speed * 9);
		level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, under), at.x, at.y + 0.1, at.z, many, 0.35, 0.05, 0.35, 0.1);
		if (under.is(BlockTags.SNOW) || under.is(BlockTags.ICE)) {
			level.sendParticles(ParticleTypes.SNOWFLAKE, at.x, at.y + 0.2, at.z, many / 2, 0.3, 0.1, 0.3, 0.05);
		}
		if (age % 5 == 0) {
			under.getSounds(level).stepSound().ifPresent(sound -> Sfx.play(level, at, sound.value(), (float) Math.min(1, 0.3 + speed * 0.6), (float) (0.8 + speed * 0.5)));
		}
		if (age % 9 == 0) {
			Sfx.play(level, at, City.sound("block.copper.hit"), 0.25f, 1.8f);
		}
	}

	@Override
	void land(double height) {
		if (height > 1.5) {
			speed *= 0.85;
			Sfx.play(level, at, City.sound("block.copper.place"), 1f, 0.8f);
			level.levelEvent(LevelEvent.PARTICLES_DESTROY_BLOCK, BlockPos.containing(at.x, at.y - 0.3, at.z), Block.getId(under()));
		}
	}

	@Override
	void bump(double hard) {
		Sfx.play(level, at, City.sound("block.copper.break"), (float) Math.min(1.2, 0.4 + hard), 0.7f);
		level.sendParticles(ParticleTypes.CRIT, at.x, at.y + 0.4, at.z, 10, 0.3, 0.2, 0.3, 0.3);
	}

	@Override
	protected void end(boolean cut) {
		super.end(cut);
		if (!cut && far > 12) {
			City.tell(owner, "&f" + Math.round(far) + " &7blocks, &f" + Math.round(best * 20) + " &7blocks a second at best");
		}
	}
}
