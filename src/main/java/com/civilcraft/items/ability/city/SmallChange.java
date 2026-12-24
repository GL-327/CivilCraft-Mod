package com.civilcraft.items.ability.city;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Terrain;
import com.civilcraft.vfx.Viewers;
import java.util.HashSet;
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

/** Small Change: a coin flicked from the thumb that grows while it rolls and bowls over what stands in its way. */
final class SmallChange extends Act {
	static final double HIT = 420;
	private static final int GOLD = 0xFFD257;
	private static final int FLICK = 9;
	private static final int LIES = 9;
	private static final double AHEAD = 1.6;
	/** The coin's picture is so many blocks high at size 1. */
	private static final double DRAWN = 0.95;

	private final Vec3 dir;
	private final float yaw;
	private final Vec3 hand;
	private final CoinRoll roll;
	private final CoinRoll.Ground ground;
	private final Thrown coin;
	private final Set<UUID> met = new HashSet<>();
	private int fell = -1;

	private SmallChange(AbilityUse use, Vec3 dir, Vec3 start) {
		super(use.player());
		this.dir = dir;
		// The coin's edge looks along the way: its right side goes ahead.
		yaw = (float) Math.toDegrees(Math.atan2(-dir.z, dir.x));
		hand = owner.getEyePosition().add(dir.scale(0.5)).add(0, -0.35, 0);
		roll = new CoinRoll(start.x, start.y, start.z, dir.x, dir.z);
		BlockPos.MutableBlockPos scratch = new BlockPos.MutableBlockPos();
		ground = (x, z, near) -> Terrain.surface(level, x, z, near + 0.01, 1, 6, scratch);
		coin = new Thrown(owner, use.stack(), City.COIN, hand, xf -> xf.rotY(yaw).scale(0.2f), GOLD);
	}

	static boolean flick(AbilityUse use) {
		ServerPlayer player = use.player();
		if (Act.of(player, SmallChange.class) != null) {
			return false;
		}
		Vec3 dir = Vec3.directionFromRotation(0, player.getYRot()), feet = player.position();
		BlockPos.MutableBlockPos scratch = new BlockPos.MutableBlockPos();
		double floor = Terrain.surface(use.level(), feet.x, feet.z, feet.y + 0.01, 0, 4, scratch);
		if (Double.isNaN(floor)) {
			return City.refuse(player, "There is no ground for it to roll on.");
		}
		Vec3 from = feet.add(0, 0.5, 0);
		HitResult wall = use.level().clip(new ClipContext(from, from.add(dir.scale(AHEAD + 0.4)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
		double ahead = wall.getType() == HitResult.Type.MISS ? AHEAD : Math.max(0.2, wall.getLocation().distanceTo(from) - 0.4);
		Vec3 start = feet.add(dir.scale(ahead));
		double there = Terrain.surface(use.level(), start.x, start.z, floor + 0.01, 0, 4, scratch);
		start = Double.isNaN(there) ? new Vec3(feet.x, floor, feet.z) : new Vec3(start.x, there, start.z);
		new SmallChange(use, dir, start).begin();
		Sfx.play(use.level(), player.getEyePosition(), SoundEvents.NOTE_BLOCK_BELL.value(), 1f, 2f);
		Sfx.play(use.level(), player.getEyePosition(), City.sound("block.copper.hit"), 0.8f, 1.9f);
		return true;
	}

	@Override
	protected boolean step(int age) {
		if (age < FLICK) {
			up(age + 1);
			return true;
		}
		if (fell < 0) {
			if (roll.roll(ground)) {
				rolling(age);
				bowl();
			} else {
				stop(age);
			}
			return true;
		}
		int tick = age - fell;
		if (tick <= CoinRoll.FALLS) {
			spin(tick);
			return true;
		}
		if (tick == CoinRoll.FALLS + 1) {
			Vec3 at = coin.at();
			City.shout(level, at.add(0, 0.8, 0), "&6Heads", 1.1f, 20);
			Sfx.play(level, at, City.sound("block.copper.place"), 1f, 0.7f);
		}
		return tick < CoinRoll.FALLS + LIES || !coin.comesHome((float) (roll.radius() * 2 / DRAWN));
	}

	/** Off the thumb, up and down on its edge in front of the player. */
	private void up(int tick) {
		double k = tick / (double) FLICK;
		Vec3 end = new Vec3(roll.x(), roll.y() + roll.radius(), roll.z());
		Vec3 at = hand.lerp(end, k).add(0, Math.sin(k * Math.PI) * 1.5, 0);
		float size = (float) (roll.radius() * 2 / DRAWN);
		coin.to(at, xf -> xf.rotY(yaw).rotX((float) (k * 1080)).scale(size), 1);
		level.sendParticles(ParticleTypes.WAX_ON, at.x, at.y, at.z, 1, 0.05, 0.05, 0.05, 1);
		if (tick == FLICK) {
			Sfx.play(level, end, City.sound("block.copper.place"), 1f, 1.5f);
			Fx.ring(level, end.add(0, -roll.radius() + 0.05, 0), 0.7, GOLD, 8);
		}
	}

	private void rolling(int age) {
		double r = roll.radius();
		Vec3 at = new Vec3(roll.x(), roll.y() + r, roll.z());
		coin.to(at, xf -> xf.rotY(yaw).rotZ((float) -roll.turn()).scale((float) (2 * r / DRAWN)), 1);
		level.sendParticles(ParticleTypes.DUST_PLUME, at.x - dir.x * r, roll.y() + 0.1, at.z - dir.z * r, 2, 0.12, 0.02, 0.12, 0.02);
		level.sendParticles(ParticleTypes.WAX_ON, at.x, at.y, at.z, 2, r * 0.6, r * 0.6, r * 0.6, 1);
		if (age % 3 == 0) {
			// The bigger it is, the deeper it rumbles.
			Sfx.play(level, at, City.sound("block.copper.step"), (float) (0.6 + r * 0.5), (float) (1.7 - r * 0.8));
			Sfx.play(level, at, SoundEvents.RAVAGER_STEP, (float) (r * 0.5), 1.3f);
		}
		if (age % 2 == 0) {
			hoop(at, r, 0);
		}
	}

	/** The coin for Bedrock: a hoop that stands on the ground, or lies when it leans. */
	private void hoop(Vec3 middle, double r, double lean) {
		if (Viewers.bedrockNear(level, middle).isEmpty()) {
			return;
		}
		Vec3 up = new Vec3(0, Math.cos(Math.toRadians(lean)), 0).add(new Vec3(-dir.z, 0, dir.x).scale(Math.sin(Math.toRadians(lean))));
		int points = (int) Math.ceil(10 + r * 10);
		for (int i = 0; i < points; i++) {
			double a = Math.PI * 2 * i / points;
			Vec3 at = middle.add(dir.scale(Math.cos(a) * r)).add(up.scale(Math.sin(a) * r));
			Viewers.particle(level, at, Viewers.dust(GOLD, 1.2f), 1, 0, 0, 0, 0);
		}
	}

	private void bowl() {
		double r = roll.radius();
		Vec3 at = new Vec3(roll.x(), roll.y() + r, roll.z());
		for (LivingEntity enemy : level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(at, r * 2 + 4, r * 2 + 3, r * 2 + 4), Gear.enemies(owner))) {
			if (met.contains(enemy.getUUID()) || !roll.meets(enemy.getX(), enemy.getY(), enemy.getZ(), enemy.getBbHeight(), enemy.getBbWidth() / 2)) {
				continue;
			}
			met.add(enemy.getUUID());
			if (!Damage.deal(enemy, owner, Hit.ability(HIT, 1.0).knockback(0))) {
				continue;
			}
			Vec3 chest = enemy.position().add(0, enemy.getBbHeight() / 2, 0);
			Fx.impact(level, chest, 0.6, GOLD);
			Sfx.play(level, chest, City.sound("block.copper.break"), 1.1f, 0.7f);
			Sfx.play(level, chest, SoundEvents.NOTE_BLOCK_BELL.value(), 0.9f, 0.7f + 0.12f * Math.min(8, met.size()));
			if (!Gear.resistsControl(enemy)) {
				double side = roll.side(enemy.getX(), enemy.getZ()) >= 0 ? 1 : -1;
				enemy.setDeltaMovement(new Vec3(-dir.z * side, 0, dir.x * side).scale(0.85).add(dir.scale(0.45)).add(0, 0.42, 0));
				enemy.needsSync = true;
				if (enemy instanceof ServerPlayer hit) {
					hit.connection.send(new ClientboundSetEntityMotionPacket(hit));
				}
			}
		}
	}

	private void stop(int age) {
		fell = age;
		double r = roll.radius();
		Vec3 at = new Vec3(roll.x(), roll.y() + r, roll.z());
		if (roll.walled()) {
			Vec3 edge = at.add(dir.scale(r));
			Fx.impact(level, edge, 0.7, GOLD);
			Sfx.play(level, edge, SoundEvents.ANVIL_LAND, 0.4f, 1.5f);
		}
	}

	/** It leans, goes round on its edge and lies down with its face up. */
	private void spin(int tick) {
		double r = roll.radius(), lean = CoinRoll.lean(tick), size = 2 * r / DRAWN;
		double high = r * Math.cos(Math.toRadians(lean)) + 0.11 * size * Math.sin(Math.toRadians(lean));
		Vec3 at = new Vec3(roll.x(), roll.y() + high, roll.z());
		float round = yaw + (float) CoinRoll.whirl(tick), over = (float) -lean, turned = (float) -roll.turn() * (1 - tick / (float) CoinRoll.FALLS);
		coin.to(at, xf -> xf.rotY(round).rotX(over).rotZ(turned).scale((float) size), 1);
		if (CoinRoll.rings(tick)) {
			Sfx.play(level, at, City.sound("block.copper.hit"), 0.8f, 1.1f + tick * 0.025f);
			Sfx.play(level, at, SoundEvents.NOTE_BLOCK_BELL.value(), 0.35f, 1.4f + tick * 0.018f);
		}
		if (tick % 3 == 0) {
			hoop(at, r, lean);
		}
	}

	@Override
	protected void end(boolean cut) {
		coin.back();
	}
}
