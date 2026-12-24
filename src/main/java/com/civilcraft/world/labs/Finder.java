package com.civilcraft.world.labs;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Terrain;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The Lab Finder. Thrown, it flies a short way toward the nearest wrecked lab or running doorway in the first copy, straight and
 * true, then drops where it lands or breaks, the way the thing it is modelled on does. Every running doorway on the server shows,
 * wherever it stands.
 */
public final class Finder {
	public static final String ID = "lab_finder";
	static final double FLIGHT = 12;
	private static final int FLIGHT_TICKS = 24;
	static final double BREAK_CHANCE = 0.2;
	/** Closer than this it says it is here rather than flying. */
	static final double HERE = 24;

	/** A place it can point at. */
	record Target(double x, double z, boolean door) {
	}

	private Finder() {
	}

	/** The nearest target to {@code x, z}, or null when there are none. */
	static @Nullable Target nearest(List<Target> targets, double x, double z) {
		Target best = null;
		double bestDistance = Double.MAX_VALUE;
		for (Target target : targets) {
			double distance = Math.hypot(target.x() - x, target.z() - z);
			if (distance < bestDistance) {
				best = target;
				bestDistance = distance;
			}
		}
		return best;
	}

	/** Where one flight ends: a short way along the line to the target, never past it. */
	static double[] landing(double x, double z, Target target) {
		double dx = target.x() - x;
		double dz = target.z() - z;
		double distance = Math.hypot(dx, dz);
		double reach = Math.min(FLIGHT, distance);
		return distance < 1e-6 ? new double[] {x, z} : new double[] {x + dx / distance * reach, z + dz / distance * reach};
	}

	static boolean breaks(double roll) {
		return roll < BREAK_CHANCE;
	}

	/** Every wrecked lab, built or not, every ring hall that stands and every running doorway in the first copy. */
	static List<Target> targets(ServerLevel overworld) {
		List<Target> targets = new ArrayList<>();
		for (Labs.Lab lab : Labs.all()) {
			if (!lab.gaveUp) {
				targets.add(new Target(lab.x, lab.z, false));
			}
		}
		for (int[] hall : LabCities.halls()) {
			targets.add(new Target(hall[0], hall[1], false));
		}
		for (Vec3 door : Doors.openIn(overworld)) {
			targets.add(new Target(door.x, door.z, true));
		}
		return targets;
	}

	/** Right click: throws it toward the nearest. False when it cannot work, and then nothing is used. */
	public static boolean use(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = player.level();
		if (level != Tasks.server().overworld()) {
			Txt.actionBar(player, "&cIt only reads the first copy.");
			return false;
		}
		Target target = nearest(targets(level), player.getX(), player.getZ());
		if (target == null) {
			Txt.actionBar(player, "&cIt does not know where to go.");
			return false;
		}
		if (Math.hypot(target.x() - player.getX(), target.z() - player.getZ()) < HERE) {
			Txt.actionBar(player, target.door() ? "&bA doorway is running right here." : "&bThe lab is right here.");
			return false;
		}
		ItemStack flying = use.stack().copyWithCount(1);
		if (!player.isCreative()) {
			use.stack().shrink(1);
		}
		launch(player, level, flying, target);
		return true;
	}

	private static void launch(ServerPlayer player, ServerLevel level, ItemStack flying, Target target) {
		double[] land = landing(player.getX(), player.getZ(), target);
		double ground = Terrain.surface(level, land[0], land[1], player.getY() + 2, 12, 24, new BlockPos.MutableBlockPos());
		Vec3 end = new Vec3(land[0], Double.isNaN(ground) ? player.getY() : ground, land[1]);
		Vec3 start = player.getEyePosition();
		boolean breaks = breaks(player.getRandom().nextDouble());
		Sfx.play(level, start, SoundEvents.ENDER_EYE_LAUNCH, 1f, 0.8f);
		int[] step = {0};
		Tasks.Handle[] handle = new Tasks.Handle[1];
		handle[0] = Tasks.every(1, () -> {
			step[0]++;
			double t = Math.min(1, step[0] / (double) FLIGHT_TICKS);
			Vec3 at = start.lerp(end.add(0, 0.5, 0), t).add(0, Math.sin(Math.PI * t) * 3, 0);
			level.sendParticles(target.door() ? ParticleTypes.REVERSE_PORTAL : ParticleTypes.END_ROD, at.x, at.y, at.z, 2, 0.05, 0.05, 0.05, 0.01);
			level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, 1, 0.05, 0.05, 0.05, 0.02);
			if (step[0] >= FLIGHT_TICKS) {
				handle[0].cancel();
				land(level, end, flying, breaks);
			}
		});
	}

	private static void land(ServerLevel level, Vec3 end, ItemStack flying, boolean breaks) {
		if (breaks) {
			Sfx.burst(level, end.add(0, 0.5, 0), ParticleTypes.POOF, 12, 0.1);
			Sfx.play(level, end, SoundEvents.ENDER_EYE_DEATH, 1f, 0.8f);
			return;
		}
		level.addFreshEntity(new ItemEntity(level, end.x, end.y + 0.3, end.z, flying));
		Sfx.play(level, end, SoundEvents.COPPER_BULB_TURN_ON, 1f, 1.2f);
	}
}
