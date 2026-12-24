package com.civilcraft.items.ability.city;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Vfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** The bird of The Last Post on one half of its way, from the sender up or down to whom it is for. It carries what it brings under its belly. */
final class PaperBird {
	private static final int PAPER = 0xF7EFD8;
	private static final float SIZE = 1.15f;
	private static final int STEP = 2;

	private final ServerPlayer near;
	private final ServerLevel level;
	private final boolean leaves;
	private final int ticks;
	private final Vec3 ahead;
	private final Vec3 right;
	/** Less than 1 under a low ceiling: the bow is so much flatter. */
	private final double room;
	private final float load;
	private final Scene scene;
	private final List<ItemDisplayElement> parts = new ArrayList<>();

	/** It flies beside {@code near} and moves with them, so it reaches somebody who runs as well. */
	PaperBird(ServerPlayer near, ItemStack carried, boolean leaves, int ticks) {
		this.near = near;
		this.level = near.level();
		this.leaves = leaves;
		this.ticks = ticks;
		ahead = Vec3.directionFromRotation(0, near.getYRot());
		right = new Vec3(-ahead.z, 0, ahead.x);
		Vec3 eye = near.getEyePosition();
		BirdPath.Spot top = leaves ? BirdPath.leaves(1) : BirdPath.comes(0);
		Vec3 far = near.position().add(ahead.scale(top.ahead())).add(right.scale(top.right())).add(0, top.up(), 0);
		HitResult wall = level.clip(new ClipContext(eye, far, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, near));
		room = wall.getType() == HitResult.Type.MISS ? 1 : Math.max(0.2, wall.getLocation().distanceTo(eye) / far.distanceTo(eye) - 0.1);
		// A block in a frame is drawn at half its size, so it is made bigger than the flat things.
		load = carried.getItem() instanceof BlockItem ? 0.75f : 0.42f;
		scene = Scene.on(near).budget(SceneVfx.Kind.ESSENTIAL, 4).javaOnly();
		List<Xf> first = pose(0);
		for (int i = 0; i < 4; i++) {
			ItemDisplayElement part = i == 3 ? Displays.item(carried, first.get(i)) : Parts.lit(i == 0 ? "bird_body" : "bird_wing", first.get(i));
			parts.add(scene.add(Displays.viewRange(part, 1f)));
		}
		scene.lifetime(ticks + 12).start();
	}

	private Vec3 at(double k) {
		BirdPath.Spot spot = leaves ? BirdPath.leaves(k) : BirdPath.comes(k);
		return ahead.scale(spot.ahead() * room).add(right.scale(spot.right() * room)).add(0, 1.1 + (spot.up() - 1.1) * room, 0);
	}

	/** Body, wing, wing and what it carries, as seen from the feet of whoever it flies with. */
	private List<Xf> pose(int age) {
		double k = Math.min(1, age / (double) ticks);
		Vec3 now = at(k), way = at(Math.min(1, k + 0.05)).subtract(at(Math.max(0, k - 0.05)));
		float yaw = (float) Math.toDegrees(Math.atan2(way.x, way.z)), pitch = (float) -Math.toDegrees(Math.atan2(way.y, Math.hypot(way.x, way.z)));
		float size = (float) Math.max(0.02, (leaves ? BirdPath.leaves(k) : BirdPath.comes(k)).size() * SIZE), up = (float) BirdPath.wings(age);
		return List.of(
			Xf.at(now).rotY(yaw).rotX(pitch).scale(size),
			Xf.at(now).rotY(yaw).rotX(pitch).rotZ(up).scale(size),
			Xf.at(now).rotY(yaw).rotX(pitch).rotZ(180 - up).scale(size),
			Xf.at(now.add(0, -0.34 * size, 0)).rotY(yaw).scale(load * size));
	}

	void fly(int age) {
		if (age % STEP == 1 && !scene.isEnded()) {
			List<Xf> next = pose(age + STEP);
			for (int i = 0; i < 4; i++) {
				scene.tween(parts.get(i), next.get(i), STEP);
			}
		}
		Vec3 now = near.position().add(at(Math.min(1, age / (double) ticks)));
		level.sendParticles(ParticleTypes.WHITE_ASH, now.x, now.y, now.z, 2, 0.1, 0.1, 0.1, 0);
		Viewers.particle(level, now, Viewers.dust(PAPER, 1.6f), 4, 0.16, 0.08, 0.16, 0);
		if (age % 6 == 0) {
			Sfx.play(level, now, SoundEvents.PARROT_FLY, 0.6f, 1.2f);
			Sfx.play(level, now, SoundEvents.BOOK_PAGE_TURN.value(), 0.25f, 1.8f);
		}
	}

	/** It folds itself up into nothing. */
	void fold() {
		if (!scene.isEnded()) {
			Vfx.puff(level, near.position().add(at(1)), 0.6, PAPER);
			scene.stop();
		}
	}
}
