package com.civilcraft.items.ability.finds;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/**
 * The Doorstop: a wedge from under a door that was held for years. Kicked into the ground it holds a line in front of its owner. What is
 * beyond the line stays beyond it. What has already come past is not held, and a boss leans on it for a second and is through.
 */
final class Doorstop extends Act {
	static final int HOLDS = 120;
	static final int BOSS = 20;
	/** Half the width of the line. */
	static final double HALF = 4.5;
	private static final double AHEAD = 1.8;
	private static final double DEEP = 6;
	private static final double SHOVE = 0.32;
	private static final int AMBER = 0xF2A33C;
	private static final int PANES = 3;
	private static final float TALL = 3.2f;

	private final Vec3 at;
	private final Vec3 out;
	private final Vec3 along;
	private final Scene scene;
	private final List<ItemDisplayElement> panes = new ArrayList<>();
	private final ItemDisplayElement wedge;
	private final Map<LivingEntity, Integer> leaning = new HashMap<>();
	private final Set<LivingEntity> past = new HashSet<>();
	private int pushed;

	private Doorstop(ServerPlayer owner, Vec3 out) {
		super(owner);
		this.out = out;
		along = new Vec3(-out.z, 0, out.x);
		at = owner.position().add(out.scale(AHEAD));
		scene = Scene.at(level, at).budget(SceneVfx.Kind.ESSENTIAL, PANES + 1);
		for (int i = 0; i < PANES; i++) {
			panes.add(scene.add(Displays.viewRange(Displays.fullBright(Displays.item(Fx.stack("scanline_grid", AMBER), pane(i, 0.02f))), 0.8f)));
		}
		wedge = scene.add(Displays.viewRange(Finds.piece("wedge", wedge(0.02f, 1)), 0.8f));
		scene.start();
	}

	static boolean hold(AbilityUse use) {
		ServerPlayer player = use.player();
		if (!player.onGround()) {
			return City.refuse(player, "Stand on the ground to kick it in.");
		}
		Doorstop old = Act.of(player, Doorstop.class);
		if (old != null) {
			old.finish(false);
		}
		new Doorstop(player, Vec3.directionFromRotation(0, player.getYRot())).begin();
		Sfx.play(use.level(), player.position(), SoundEvents.WOODEN_TRAPDOOR_CLOSE, 1f, 0.6f);
		Sfx.play(use.level(), player.position(), SoundEvents.ANVIL_LAND, 0.35f, 1.5f);
		return true;
	}

	private float yaw() {
		return (float) Math.toDegrees(Math.atan2(out.x, out.z));
	}

	private Xf pane(int index, float share) {
		float wide = (float) (HALF * 2 / PANES);
		Vec3 middle = along.scale((index - (PANES - 1) / 2.0) * wide).add(0, TALL / 2 * share + 0.02, 0);
		return Xf.at(middle).rotY(yaw()).scale(wide, TALL * share, 1);
	}

	private Xf wedge(float size, double drop) {
		// Its thin end points at whatever is coming.
		return Xf.at(0, 0.4 - drop * 0.5, 0).rotY(yaw() + 90).scale(size);
	}

	@Override
	protected boolean step(int age) {
		if (age == 1) {
			for (int i = 0; i < PANES; i++) {
				scene.tween(panes.get(i), pane(i, 1), 4);
			}
			scene.tween(wedge, wedge(1.5f, 0), 3);
		} else if (age == HOLDS - 6) {
			for (int i = 0; i < PANES; i++) {
				scene.tween(panes.get(i), pane(i, 0.02f), 6);
			}
			scene.tween(wedge, wedge(0.02f, 1), 6);
		}
		for (LivingEntity creature : Gear.nearby(level, at, HALF + DEEP, Gear.enemies(owner))) {
			keep(creature, age);
		}
		if (age % 8 == 0) {
			Viewers.line(level, at.subtract(along.scale(HALF)).add(0, 0.15, 0), at.add(along.scale(HALF)).add(0, 0.15, 0), Viewers.dust(AMBER, 1.4f), 0.7);
		}
		return age < HOLDS;
	}

	private void keep(LivingEntity creature, int age) {
		Vec3 from = creature.position().subtract(at);
		double depth = from.dot(out), side = Math.abs(from.dot(along)), half = creature.getBbWidth() / 2;
		if (age == 0 && depth < half || depth < -DEEP / 2) {
			past.add(creature);
		}
		// Round the end of the line, over it or on this side already.
		if (past.contains(creature) || side > HALF + half || from.y > TALL + 1 || from.y < -3) {
			if (depth < 0) {
				past.add(creature);
			}
			return;
		}
		if (depth > half + 0.25) {
			return;
		}
		int leans = leaning.merge(creature, 1, Integer::sum);
		if (City.isBoss(creature) && leans > BOSS) {
			past.add(creature);
			Sfx.play(level, creature.position(), City.sound("block.glass.break"), 1f, 0.6f);
			return;
		}
		Vec3 speed = creature.getDeltaMovement();
		creature.setDeltaMovement(out.x * SHOVE, Math.min(speed.y, 0.05), out.z * SHOVE);
		creature.needsSync = true;
		if (depth < 0) {
			// A quick one was through before it could be stopped.
			Vec3 back = creature.position().add(out.scale(half + 0.3 - depth));
			if (level.noCollision(creature, creature.getBoundingBox().move(back.subtract(creature.position())))) {
				creature.teleportTo(back.x, back.y, back.z);
			}
		}
		if (pushed++ % 6 == 0) {
			Vec3 touch = at.add(along.scale(from.dot(along))).add(0, Math.min(TALL - 0.4, creature.getBbHeight() * 0.6), 0);
			Fx.ring(level, touch, 0.7, AMBER, 8);
			Sfx.play(level, touch, SoundEvents.SHIELD_BLOCK.value(), 0.5f, 1.3f);
		}
	}

	@Override
	protected void end(boolean cut) {
		scene.stop();
		if (!cut) {
			Sfx.play(level, at, SoundEvents.WOODEN_TRAPDOOR_OPEN, 1f, 0.8f);
		}
	}
}
