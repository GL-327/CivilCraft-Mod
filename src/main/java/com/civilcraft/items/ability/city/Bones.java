package com.civilcraft.items.ability.city;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Old Marrow as she is seen: seven pieces of bone and light that hang on something that moves, with legs that swing from their joints. */
final class Bones {
	static final int LIGHT = 0xFFE2A0;
	private static final float SIZE = 1.7f;
	/** The middle of her back over the ground, and how deep she starts under it. */
	private static final double BACK = 2.2;
	private static final double DEEP = 5.4;
	/** Where the pieces hang, in blocks to the left, up and forward of the middle of her back. */
	private static final double UNIT = SIZE / 16;
	private static final double[][] LEGS = {{-3.9, 2, 11.4}, {3.9, 2, 11.4}, {-3.4, 1.2, -18}, {3.4, 1.2, -18}};
	private static final double[] SKULL = {0, 15.2, 29.6};
	private static final double[] TAIL = {0, 1.8, -20.4};
	/** The saddle first, then behind it, then on the shoulders. */
	private static final double[][] SEATS = {{6.9, -2.6}, {5.6, -11}, {6.6, 9}};
	private static final double SITTING = 0.55;
	private static final int BEAT = 2;

	private final Entity carrier;
	private final Scene scene;
	private final Vec3 dir;
	private final float yaw;
	private final ItemDisplayElement body;
	private final ItemDisplayElement skull;
	private final ItemDisplayElement tail;
	private final ItemDisplayElement[] legs = new ItemDisplayElement[4];
	private int tossed = -100;

	private Bones(Entity carrier, float yaw) {
		this.carrier = carrier;
		this.yaw = yaw;
		dir = Vec3.directionFromRotation(0, yaw);
		scene = Scene.on(carrier).budget(SceneVfx.Kind.ESSENTIAL, 7).javaOnly();
		body = hang("marrow_body", part(0, 0, 0, 0));
		skull = hang("marrow_skull", part(SKULL, 0));
		tail = hang("marrow_tail", part(TAIL, 0));
		for (int i = 0; i < 4; i++) {
			legs[i] = hang(i < 2 ? "marrow_foreleg" : "marrow_hindleg", part(LEGS[i], 0));
		}
		scene.start();
	}

	/** Makes her, still under the ground. Null when nothing can be spawned there. */
	static @Nullable Bones rise(ServerLevel level, Vec3 floor, float yaw) {
		Entity carrier = Seat.carrier(level, floor.add(0, BACK - DEEP, 0), false);
		return carrier == null ? null : new Bones(carrier, yaw);
	}

	private ItemDisplayElement hang(String name, Xf xf) {
		ItemDisplayElement element = Displays.viewRange(Parts.lit(name, xf), 1.2f);
		element.setTeleportDuration(Seat.GLIDE);
		element.setYaw(yaw);
		return scene.add(element);
	}

	private static Xf part(double[] at, double turn) {
		return part(at[0], at[1], at[2], turn);
	}

	private static Xf part(double x, double y, double z, double turn) {
		return Xf.at(x * UNIT, y * UNIT, z * UNIT).rotX((float) turn).scale(SIZE);
	}

	/** She comes up out of the ground, shaking herself. */
	void lift(Vec3 floor, double k) {
		double up = 1 - Math.pow(1 - Math.min(1, k + 0.07), 2);
		carrier.setPos(floor.add(0, BACK - DEEP * (1 - up), 0));
		if ((int) Math.round(k * 14) % 3 == 1) {
			double shake = Math.sin(k * 20) * 9;
			scene.tween(skull, part(SKULL, -18 * (1 - k) + shake * 0.5), 3);
			scene.tween(tail, part(TAIL, shake), 3);
		}
		motes(floor.add(0, 1, 0), 4);
	}

	void run(Vec3 floor, int age) {
		carrier.setPos(floor.add(0, BACK + Gallop.bob(age), 0));
		if (age % BEAT == 0) {
			int next = age + BEAT;
			for (int i = 0; i < 4; i++) {
				// A leg swings forward when it turns against the clock seen from her right.
				scene.tween(legs[i], part(LEGS[i], -Gallop.leg(next, i < 2, i % 2 == 0)), BEAT);
			}
			double sway = Math.sin(next * Math.PI / 8);
			boolean tossing = age - tossed < 8;
			scene.tween(skull, part(SKULL, tossing ? age - tossed < 3 ? 34 : -22 : 5 + sway * 6), BEAT);
			scene.tween(tail, part(TAIL, 24 + sway * 12), BEAT);
			scene.tween(body, part(0, 0, 0, sway * 3), BEAT);
		}
		motes(floor.add(dir.scale(-1)).add(0, 1.6, 0), 3);
		ServerLevel level = scene.level();
		level.sendParticles(ParticleTypes.DUST_PLUME, floor.x, floor.y + 0.1, floor.z, 4, 0.9, 0.05, 0.9, 0.02);
		forBedrock(floor);
	}

	/** She lowers her head and throws somebody over it. */
	void toss(int age) {
		tossed = age;
	}

	/** Where the feet of a rider would be if they stood up. */
	Vec3 seat(Vec3 floor, int age, int place) {
		double[] at = SEATS[place];
		return floor.add(dir.scale(at[1] * UNIT)).add(0, BACK + Gallop.bob(age) + at[0] * UNIT - SITTING, 0);
	}

	void fade(Vec3 floor, int ticks) {
		for (ItemDisplayElement element : new ItemDisplayElement[] {body, skull, tail, legs[0], legs[1], legs[2], legs[3]}) {
			scene.tween(element, Xf.at(dir.x * 0, 1.2, 0).scale(0.01f), ticks - 1);
		}
		ServerLevel level = scene.level();
		Vec3 middle = floor.add(0, 2, 0);
		Fx.burst(level, middle, 3, LIGHT, 16, 24, "mote");
		level.sendParticles(ParticleTypes.END_ROD, middle.x, middle.y, middle.z, 40, 1.4, 1, 1.4, 0.05);
	}

	void gone() {
		scene.stop();
		Seat.drop(carrier);
	}

	private void motes(Vec3 at, int count) {
		scene.level().sendParticles(ParticleTypes.WAX_ON, at.x, at.y, at.z, count, 0.7, 0.9, 0.7, 2);
	}

	/** For Bedrock she is drawn in dust: her back, her neck, four legs and the antlers. */
	private void forBedrock(Vec3 floor) {
		ServerLevel level = scene.level();
		if (Viewers.bedrockNear(level, floor).isEmpty()) {
			return;
		}
		ParticleOptions dust = Viewers.dust(LIGHT, 1.5f);
		Vec3 right = new Vec3(-dir.z, 0, dir.x), back = floor.add(0, BACK + 0.6, 0);
		Vec3 neck = back.add(dir.scale(2.2)).add(0, 0.6, 0), head = back.add(dir.scale(4.4)).add(0, 1, 0);
		Viewers.line(level, back.subtract(dir.scale(3)), neck, dust, 0.45);
		Viewers.line(level, neck, head, dust, 0.45);
		for (int side = -1; side <= 1; side += 2) {
			Viewers.line(level, head.subtract(dir), head.add(right.scale(side * 1.1)).add(0, 1.7, 0), dust, 0.5);
			Viewers.line(level, back.add(dir.scale(1.3)).add(right.scale(side * 0.4)), floor.add(dir.scale(1.3)).add(right.scale(side * 0.4)), dust, 0.6);
			Viewers.line(level, back.add(dir.scale(-1.9)).add(right.scale(side * 0.4)), floor.add(dir.scale(-1.9)).add(right.scale(side * 0.4)), dust, 0.6);
		}
	}
}
