package com.civilcraft.items.ability.city;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Terrain;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Old Marrow's Bell: the beast whose bones hold up the lodge comes out of the ground behind you, runs and takes you along. */
final class OldMarrow extends Act {
	static final double HIT = 650;
	private static final int RISE = 14;
	private static final int FADE = 12;
	/** Ticks from the ground to the saddle. */
	private static final int SCOOP = 8;
	private static final int SEATS = 3;

	private static final class Rider {
		final Seat seat;
		final Vec3 from;
		final int since;
		final int place;

		Rider(Seat seat, Vec3 from, int since, int place) {
			this.seat = seat;
			this.from = from;
			this.since = since;
			this.place = place;
		}
	}

	private final Vec3 dir;
	private final Gallop gallop;
	private final Gallop.Ground ground;
	private final Bones bones;
	private final List<Rider> riders = new ArrayList<>();
	private final Set<UUID> met = new HashSet<>();
	private int stopped = -1;

	private OldMarrow(ServerPlayer owner, Vec3 dir, Vec3 start, double length, Bones bones) {
		super(owner);
		this.dir = dir;
		this.bones = bones;
		BlockPos.MutableBlockPos scratch = new BlockPos.MutableBlockPos();
		ground = (x, z, near) -> Terrain.surface(level, x, z, near + 0.01, 2, 5, scratch);
		gallop = new Gallop(start.x, start.y, start.z, dir.x, dir.z, length);
	}

	static boolean ring(AbilityUse use) {
		ServerPlayer player = use.player();
		if (Act.of(player, OldMarrow.class) != null) {
			return false;
		}
		Vec3 dir = Vec3.directionFromRotation(0, player.getYRot());
		Vec3 feet = player.position();
		double floor = Terrain.surface(use.level(), feet.x, feet.z, feet.y + 0.01, 1, 4, new BlockPos.MutableBlockPos());
		if (Double.isNaN(floor)) {
			return City.refuse(player, "She needs ground under her feet.");
		}
		Vec3 here = new Vec3(feet.x, floor, feet.z);
		double behind = behind(player, here, dir);
		Vec3 start = here.subtract(dir.scale(behind));
		double low = Terrain.surface(use.level(), start.x, start.z, floor + 0.01, 1, 3, new BlockPos.MutableBlockPos());
		Bones bones = Bones.rise(use.level(), Double.isNaN(low) ? start : new Vec3(start.x, low, start.z), player.getYRot());
		if (bones == null) {
			return false;
		}
		new OldMarrow(player, dir, new Vec3(start.x, Double.isNaN(low) ? floor : low, start.z), behind + Gallop.AHEAD, bones).begin();
		Sfx.play(use.level(), feet, SoundEvents.NOTE_BLOCK_COW_BELL.value(), 1.6f, 0.6f);
		Sfx.play(use.level(), feet, SoundEvents.BELL_BLOCK, 0.7f, 0.7f);
		return true;
	}

	/** How far behind the player she has room to come up, up to {@link Gallop#BEHIND}. */
	private static double behind(ServerPlayer player, Vec3 here, Vec3 dir) {
		Vec3 from = here.add(0, 1.2, 0);
		HitResult hit = player.level().clip(new ClipContext(from, from.subtract(dir.scale(Gallop.BEHIND + 0.5)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
		return hit.getType() == HitResult.Type.MISS ? Gallop.BEHIND : Math.max(0.5, hit.getLocation().distanceTo(from) - 0.5);
	}

	@Override
	protected boolean step(int age) {
		if (stopped >= 0) {
			return age - stopped < FADE;
		}
		if (age < RISE) {
			bones.lift(at(), age / (double) RISE);
			if (age == 1) {
				Sfx.play(level, at(), SoundEvents.RAVAGER_ROAR, 1f, 0.55f);
				Fx.crack(level, at(), 2.8, Bones.LIGHT, 40);
			}
			if (age % 3 == 0) {
				Sfx.play(level, at(), City.sound("block.rooted_dirt.break"), 1.2f, 0.6f);
				level.sendParticles(ParticleTypes.POOF, at().x, at().y + 0.2, at().z, 8, 0.9, 0.1, 0.9, 0.04);
			}
			return true;
		}
		if (!gallop.stride(ground)) {
			halt(age);
			return true;
		}
		bones.run(at(), age);
		trample();
		scoop(age);
		carry(age);
		if (age % 4 == 0) {
			Sfx.play(level, at(), SoundEvents.HORSE_GALLOP, 1.4f, 0.5f);
			Sfx.play(level, at(), SoundEvents.RAVAGER_STEP, 0.8f, 0.8f);
		}
		if (age % 8 == 0) {
			Sfx.play(level, at(), SoundEvents.NOTE_BLOCK_COW_BELL.value(), 0.9f, 0.6f + 0.05f * (age % 3));
		}
		return true;
	}

	private Vec3 at() {
		return new Vec3(gallop.x(), gallop.y(), gallop.z());
	}

	private void trample() {
		Vec3 front = at().add(dir.scale(1.2)).add(0, 1.5, 0);
		for (LivingEntity enemy : level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(front, 11, 7, 11), Gear.enemies(owner))) {
			if (met.contains(enemy.getUUID()) || !gallop.meets(enemy.getX(), enemy.getY(), enemy.getZ(), enemy.getBbHeight(), enemy.getBbWidth() / 2)) {
				continue;
			}
			met.add(enemy.getUUID());
			if (!Damage.deal(enemy, owner, Hit.ability(HIT, 1.0).knockback(0))) {
				continue;
			}
			Fx.impact(level, enemy.position().add(0, 0.2, 0), 0.7, Bones.LIGHT);
			Sfx.play(level, enemy.position(), SoundEvents.GOAT_RAM_IMPACT, 1.2f, 0.6f);
			if (!Gear.resistsControl(enemy)) {
				double side = gallop.side(enemy.getX(), enemy.getZ()) >= 0 ? 1 : -1;
				enemy.setDeltaMovement(new Vec3(-dir.z * side, 0, dir.x * side).scale(0.95).add(dir.scale(0.55)).add(0, 0.55, 0));
				enemy.needsSync = true;
				if (enemy instanceof ServerPlayer hit) {
					hit.connection.send(new ClientboundSetEntityMotionPacket(hit));
				}
			}
		}
	}

	/** Friends in her way end up on her back. Whoever sneaks lets her pass. */
	private void scoop(int age) {
		if (riders.size() >= SEATS) {
			return;
		}
		for (ServerPlayer player : List.copyOf(level.players())) {
			if (riders.size() >= SEATS || met.contains(player.getUUID()) || player.isShiftKeyDown() || player.isPassenger() || !player.isAlive() || player.isSpectator()
				|| !Allies.of(owner, player) || !gallop.meets(player.getX(), player.getY(), player.getZ(), player.getBbHeight(), 0.1)) {
				continue;
			}
			met.add(player.getUUID());
			Vec3 from = player.position();
			Seat seat = Seat.take(player, from, true);
			if (seat == null) {
				continue;
			}
			riders.add(new Rider(seat, from, age, freePlace()));
			bones.toss(age);
			Sfx.play(level, from, SoundEvents.HORSE_SADDLE.value(), 1f, 0.8f);
			City.tell(player, "&fHold on. &7Sneak to get off.");
		}
	}

	private int freePlace() {
		for (int place = 0; place < SEATS; place++) {
			int each = place;
			if (riders.stream().noneMatch(rider -> rider.place == each)) {
				return place;
			}
		}
		return SEATS - 1;
	}

	private void carry(int age) {
		for (Rider rider : List.copyOf(riders)) {
			double k = Math.min(1, (age - rider.since) / (double) SCOOP);
			Vec3 to = bones.seat(at(), age, rider.place);
			Vec3 now = k >= 1 ? to : rider.from.lerp(to, k * k * (3 - 2 * k)).add(0, Math.sin(k * Math.PI) * 0.9, 0);
			if (!rider.seat.taken() || !rider.seat.move(now)) {
				riders.remove(rider);
				rider.seat.leave();
			}
		}
	}

	private void halt(int age) {
		stopped = age;
		riders.forEach(rider -> rider.seat.leave());
		riders.clear();
		bones.fade(at(), FADE);
		Sfx.play(level, at(), SoundEvents.RAVAGER_AMBIENT, 0.9f, 0.6f);
		Sfx.risingChime(level, at().add(0, 2, 0), 4, 3, 0.8f);
	}

	@Override
	protected void left(ServerPlayer player) {
		for (Rider rider : List.copyOf(riders)) {
			if (rider.seat.rider == player) {
				riders.remove(rider);
				rider.seat.leave();
			}
		}
	}

	@Override
	protected void end(boolean cut) {
		riders.forEach(rider -> rider.seat.leave());
		riders.clear();
		if (cut) {
			Vec3 middle = at().add(0, 2, 0);
			level.sendParticles(ParticleTypes.POOF, middle.x, middle.y, middle.z, 30, 1.2, 0.8, 1.2, 0.03);
		}
		bones.gone();
	}
}
