package com.civilcraft.vfx;

import com.civilcraft.items.Pack;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import java.util.function.IntToDoubleFunction;
import net.minecraft.world.entity.Display;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * A weapon cleave: the blade draws back, cuts across the arc in a few ticks and overshoots, while a tapered crescent sprite
 * rides its edge with a thin lagging smear, sparks fly off the tip and a faint line stays behind. The colour in {@link Options}
 * tints all of it. Bedrock players get coloured dust along the same path.
 */
public final class Slash {
	/** {@code glow} tints the trail (-1 for plain white); {@code ticks} is how long the blade takes to cross the arc. */
	public record Options(int ticks, int glow, boolean sound) {
		public static final Options DEFAULT = new Options(4, 0x7FD8FF, true);
	}

	private static final float DEG = (float) (Math.PI / 180.0);
	private static final int SPARKS = 4;
	private static final float MAX_STEP = 55;
	/** The swing plane is rolled so it is seen at an angle from both the wielder's eyes and a bystander's. */
	private static final float ROLL = 55;
	/** A chop comes down on a diagonal too: rolled a little and turned off the aim, so it is not edge-on from behind. */
	private static final float CHOP_ROLL = 20;
	private static final float CHOP_SLANT = 38;
	private static final float BLADE_SCALE = 0.75f;
	/** How far the swing is moved off the wielder's eye, as a share of the radius, so first person is not looking along the plane. */
	private static final float OFFSET = 0.3f;

	private Slash() {
	}

	/** Horizontal sweep centred on where the caster looks. */
	public static Scene arc(ServerLevel level, Vec3 origin, float yaw, float pitch, double radius, double sweepDegrees, ItemStack blade, Options options) {
		return swing(level, origin, yaw, pitch, radius, (float) -sweepDegrees / 2, (float) sweepDegrees / 2, false, blade, options);
	}

	/** Vertical chop from above and behind the caster down to the front, ending in a small ground hit. */
	public static Scene overhead(ServerLevel level, Vec3 origin, float yaw, float pitch, double radius, double sweepDegrees, ItemStack blade, Options options) {
		float end = 30;
		return swing(level, origin, yaw, pitch, radius, (float) (end - sweepDegrees), end, true, blade, options);
	}

	private static Scene swing(ServerLevel level, Vec3 origin, float yaw, float pitch, double radius, float from, float to, boolean vertical, ItemStack blade, Options o) {
		Scene scene = Scene.at(level, origin).budget(SceneVfx.Kind.COSMETIC, 1);
		// The pack art rides in its own scene that Bedrock players do not get; they see coloured dust along the same path.
		Scene art = Scene.at(level, origin).budget(SceneVfx.Kind.COSMETIC, 2 + SPARKS).javaOnly();
		float roll = vertical ? CHOP_ROLL : ROLL;
		float slant = vertical ? CHOP_SLANT : 0;
		Quaternionf frame = new Quaternionf().rotationYXZ((-yaw + slant) * DEG, pitch * DEG, roll * DEG);
		// Below the eye for a sweep, to the side for a chop: out of the swing plane, so the wielder sees its face.
		Vector3f lift = frame.transform(vertical ? new Vector3f((float) (radius * OFFSET), 0, 0) : new Vector3f(0, (float) (-radius * OFFSET), 0));
		// Item sprites have their tip at the upper right; lay the sprite in the swing plane with the tip pointing outward.
		Quaternionf tilt = new Quaternionf().rotateX(90 * DEG).rotateZ(45 * DEG);
		if (vertical) {
			tilt.premul(new Quaternionf().rotateZ(90 * DEG));
		}
		float scale = (float) (radius * BLADE_SCALE);
		float sweep = to - from;
		float dir = sweep < 0 ? -1 : 1;
		int steps = Math.max(Math.max(2, o.ticks()), (int) Math.ceil(Math.abs(sweep) / MAX_STEP));
		int end = 1 + steps;
		int tint = o.glow() >= 0 ? o.glow() : 0xFFFFFF;
		int hot = FxMath.lighten(tint, 0.8);
		float size = Timing.swingSize(radius * 0.95);
		// Where the blade is after share of the sweep: quick off the mark, easing into the follow through.
		IntToDoubleFunction angleAt = s -> from + sweep * Ease.OUT_CUBIC.at((double) s / steps);

		// The blade draws back a little (anticipation), cuts across, overshoots and is gone.
		ItemDisplayElement sword = scene.add(Displays.fullBright(Displays.item(Pack.solid(blade), bladePose(frame, tilt, lift, from - dir * 24, vertical, radius, 0.01f))));
		scene.at(1, () -> scene.tween(sword, bladePose(frame, tilt, lift, from - dir * 8, vertical, radius, scale), 1));
		for (int s = 1; s <= steps; s++) {
			float angle = (float) angleAt.applyAsDouble(s);
			scene.at(1 + s, () -> scene.tween(sword, bladePose(frame, tilt, lift, angle, vertical, radius, scale), 1));
		}
		scene.at(end + 1, () -> scene.tween(sword, bladePose(frame, tilt, lift, to + dir * 6, vertical, radius, 0.01f), 2));

		// A tapered crescent whose head rides the blade, a thin white edge on it, and a lagging smear that thins to an after-line.
		ItemDisplayElement body = art.add(Displays.fullBright(Displays.item(Fx.stack("swing_0", tint), arcPose(frame, vertical, lift, from, dir, 0.01f))));
		ItemDisplayElement core = art.add(Displays.fullBright(Displays.item(Fx.stack("swing_core_0", hot), arcPose(frame, vertical, lift, from, dir, 0.01f))));
		for (int s = 1; s <= steps; s++) {
			int frameNo = Timing.swingFrame(s, steps);
			float angle = (float) angleAt.applyAsDouble(s);
			art.at(1 + s, () -> {
				body.setItem(Fx.stack("swing_" + frameNo, tint));
				core.setItem(Fx.stack("swing_core_" + frameNo, hot));
				art.tween(body, arcPose(frame, vertical, lift, angle, dir, size), 1);
				art.tween(core, arcPose(frame, vertical, lift, angle, dir, size * 1.01f), 1);
			});
		}
		for (int k = 0; k < Timing.SWING_FRAMES - Timing.SWING_GROW; k++) {
			int frameNo = Timing.swingFrame(steps + 1 + k, steps);
			art.at(end + 1 + k, () -> {
				body.setItem(Fx.stack("swing_" + frameNo, tint));
				core.setItem(Fx.stack("swing_core_" + frameNo, hot));
			});
		}
		int gone = end + 1 + Timing.SWING_FRAMES - Timing.SWING_GROW;
		art.at(gone, () -> {
			art.tween(body, arcPose(frame, vertical, lift, to, dir, 0.01f), 1);
			art.tween(core, arcPose(frame, vertical, lift, to, dir, 0.01f), 1);
		});

		// Sparks come off the leading edge as it passes, fly on along the swing and drop away.
		for (int k = 0; k < SPARKS; k++) {
			int s = Math.max(1, (int) Math.ceil((k + 1.0) * steps / (SPARKS + 1) + 1));
			float angle = (float) angleAt.applyAsDouble(Math.min(steps, s));
			Vec3 spawn = point(frame, vertical, lift, angle, radius * (1.0 + 0.08 * k));
			Vec3 along = point(frame, vertical, lift, angle + dir * 14, radius * (1.15 + 0.1 * k)).add(0, 0.25 + 0.1 * k, 0);
			Vec3 fall = along.add(0, -0.5 - 0.1 * k, 0).add(along.subtract(spawn).scale(0.4));
			float sparkSize = 0.4f - 0.05f * k;
			ItemDisplayElement spark = art.add(Displays.billboard(Displays.fullBright(Displays.item(Fx.stack(k % 2 == 0 ? "spark" : "ember", hot), Xf.at(spawn).scale(0.01f))), Display.BillboardConstraints.CENTER));
			art.at(1 + s, () -> art.tween(spark, Xf.at(along).scale(sparkSize), 2));
			art.at(3 + s, () -> art.tween(spark, Xf.at(fall).scale(0.01f), 3));
		}

		// Bedrock: dust in the swing's colour along the path the blade just covered, and a bright point on the leading edge.
		for (int s = 1; s <= steps; s++) {
			double a0 = s == 1 ? from : angleAt.applyAsDouble(s - 1);
			double a1 = angleAt.applyAsDouble(s);
			scene.at(1 + s, () -> {
				for (int j = 0; j < 3; j++) {
					Vec3 at = origin.add(point(frame, vertical, lift, (float) (a0 + (a1 - a0) * (j + 1) / 3), radius * 0.95));
					Viewers.particle(level, at, Viewers.dust(tint, 1.3f), 2, 0.12, 0.12, 0.12, 0);
				}
				Vec3 edge = origin.add(point(frame, vertical, lift, (float) a1, radius * 1.05));
				Viewers.particle(level, edge, ParticleTypes.END_ROD, 1, 0.05, 0.05, 0.05, 0.02);
				Viewers.particle(level, edge, ParticleTypes.SWEEP_ATTACK, 1, 0, 0, 0, 0);
			});
		}

		Vec3 tip = origin.add(point(frame, vertical, lift, to, radius * 1.1));
		scene.at(end, () -> level.sendParticles(ParticleTypes.CRIT, tip.x, tip.y, tip.z, 4, 0.25, 0.25, 0.25, 0.25));
		if (o.sound()) {
			Sfx.play(level, origin, SoundEvents.PLAYER_ATTACK_SWEEP, 1.1f, 0.85f + level.getRandom().nextFloat() * 0.2f);
			scene.at(2, () -> Sfx.play(level, origin, SoundEvents.PLAYER_ATTACK_STRONG, 0.6f, 1.25f));
		}
		if (vertical) {
			scene.at(end, () -> groundHit(level, tip));
		}
		art.lifetime(gone + 2).start();
		return scene.lifetime(end + 4 + 3).start();
	}

	/** A short crunch where the chop lands: debris, a puff and a small ring of the real ground. */
	private static void groundHit(ServerLevel level, Vec3 tip) {
		double ground = Terrain.surface(level, tip.x, tip.z, tip.y, 3, 4, new BlockPos.MutableBlockPos());
		if (Double.isNaN(ground)) {
			return;
		}
		Vec3 hit = new Vec3(tip.x, ground, tip.z);
		BlockPos below = BlockPos.containing(hit.x, ground - 0.5, hit.z);
		level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, level.getBlockState(below)), hit.x, hit.y + 0.2, hit.z, 14, 0.5, 0.15, 0.5, 0.12);
		level.sendParticles(ParticleTypes.CLOUD, hit.x, hit.y + 0.1, hit.z, 5, 0.4, 0.05, 0.4, 0.04);
		Shockwave.ring(level, hit, 1.8, new Shockwave.Options(2, 0.3, 2, 0.8));
		Sfx.impactStack(level, hit, 0.4f);
	}

	/** Point on the swing circle: the swing axis is the frame's Y (flat) or X (overhead). */
	private static Vec3 point(Quaternionf frame, boolean vertical, Vector3f lift, float angleDeg, double r) {
		Vector3f p = total(frame, vertical, angleDeg).transform(new Vector3f(0, 0, (float) r)).add(lift);
		return new Vec3(p.x, p.y, p.z);
	}

	private static Quaternionf total(Quaternionf frame, boolean vertical, float angleDeg) {
		Quaternionf swing = vertical ? new Quaternionf().rotateX(angleDeg * DEG) : new Quaternionf().rotateY(angleDeg * DEG);
		return new Quaternionf(frame).mul(swing);
	}

	/** Blade centre sits on the arc at {@code angle}, three quarters of the way out, so the grip stays clear of the wielder. */
	private static Xf bladePose(Quaternionf frame, Quaternionf tilt, Vector3f lift, float angleDeg, boolean vertical, double radius, float scale) {
		Quaternionf total = total(frame, vertical, angleDeg);
		Vector3f offset = total.transform(new Vector3f(0, 0, (float) (radius * 0.75))).add(lift);
		return Xf.at(offset.x, offset.y, offset.z).rotate(new Quaternionf(total).mul(tilt)).scale(scale);
	}

	/**
	 * The crescent sprite lying in the swing plane with its pivot on the wielder's side. Its head sits {@link Timing#SWING_HEAD}
	 * degrees round from the sprite's top, so turning the sprite back by that much puts the head on the blade at {@code angleDeg}.
	 */
	private static Xf arcPose(Quaternionf frame, boolean vertical, Vector3f lift, float angleDeg, float dir, float size) {
		Quaternionf q = total(frame, vertical, angleDeg - dir * Timing.SWING_HEAD);
		// Sprite right runs the way the blade travels, sprite up points outward, and so the sprite's face looks along the swing axis.
		Vector3f right = vertical ? new Vector3f(0, -dir, 0) : new Vector3f(dir, 0, 0);
		Vector3f up = new Vector3f(0, 0, 1);
		Vector3f normal = right.cross(up, new Vector3f());
		q.mul(new Quaternionf().setFromNormalized(new Matrix3f().setColumn(0, right).setColumn(1, up).setColumn(2, normal)));
		return Xf.at(lift.x, lift.y, lift.z).rotate(q).scale(size);
	}
}
