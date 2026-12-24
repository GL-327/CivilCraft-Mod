package com.civilcraft.world.copies.kinds;

import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.gather.Worn;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.copies.Blk;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;

/**
 * The bob on the back of the cased coat. It hangs from the top of the A-frame between the shoulder blades and swings as whoever wears it
 * walks: out behind them when they set off, against them when they stop and from side to side with each step.
 */
final class BackBob {
	private static final Worn WORN = new Worn(BackBob::wears);
	private static final Map<UUID, BackBob> ON = new HashMap<>();
	/** The cord, how far behind the middle of the body it hangs and how far up. */
	private static final double CORD = 0.46, BACK = 0.36, TOP = 1.4;
	/** How fast it swings by itself and how soon it is still, a tick. */
	private static final double PULL = 0.13, DRAG = 0.06;
	/** Ticks of walking until it swings as wide as it can, and how long somebody may stand still before it comes to rest. */
	private static final int WIDE = 120, REST = 40;

	private final ServerPlayer player;
	private final Scene scene;
	private final DisplayElement cord, bob;
	private Vec3 before, speed = Vec3.ZERO;
	private double back, backs, side, sides, phase, walked;
	private int still;

	static void hook() {
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			if (server.getTickCount() % 20 == 3) {
				server.getPlayerList().getPlayers().forEach(player -> WORN.show(player, wears(player), who -> new BackBob(who).scene));
			}
		});
	}

	private static boolean wears(ServerPlayer player) {
		return !player.isSpectator() && player.isAlive() && (GreatPyramid.ARMOUR + "_chestplate").equals(CustomItems.idOf(player.getItemBySlot(EquipmentSlot.CHEST)));
	}

	/** How wide the bob on somebody's back swings, from 0 to 1. */
	static double wide(ServerPlayer player) {
		BackBob on = ON.get(player.getUUID());
		return on == null ? 0 : on.walked;
	}

	/** It has gone round once and hangs still again. */
	static void spend(ServerPlayer player) {
		BackBob on = ON.get(player.getUUID());
		if (on != null) {
			on.walked = 0;
		}
	}

	private BackBob(ServerPlayer player) {
		this.player = player;
		this.before = player.position();
		scene = Scene.on(player).budget(SceneVfx.Kind.COSMETIC, 2).javaOnly();
		cord = scene.add(Displays.block(Blk.of("brown_wool"), Xf.identity().scale(0.001f)));
		bob = scene.add(Displays.item(PlumbSight.stack("bob_small", 0xFFFFFF), Xf.identity().scale(0.001f)));
		ON.put(player.getUUID(), this);
		scene.every(1, this::tick);
		scene.onEnd(() -> ON.remove(player.getUUID(), this));
		scene.start();
	}

	private void tick() {
		Vec3 here = player.position(), now = here.subtract(before).multiply(1, 0, 1);
		before = here;
		if (now.lengthSqr() > 9) {
			now = Vec3.ZERO;
		}
		double yaw = Math.toRadians(player.yBodyRot);
		Vec3 ahead = new Vec3(-Math.sin(yaw), 0, Math.cos(yaw)), right = new Vec3(-Math.cos(yaw), 0, -Math.sin(yaw)), push = now.subtract(speed);
		speed = now;
		double pace = now.length();
		phase += pace * 2.6;
		if (pace > 0.06) {
			still = 0;
			walked = Math.min(1, walked + 1.0 / WIDE);
		} else if (++still > REST) {
			walked = Math.max(0, walked - 0.05);
		}
		double wide = 0.5 + 0.9 * walked;
		backs += -PULL * back - DRAG * backs + push.dot(ahead) * 2.4 + 0.02 * wide * Math.sin(phase * 2) * Math.min(1, pace * 5);
		sides += -PULL * side - DRAG * sides - push.dot(right) * 2.4 + 0.075 * wide * Math.sin(phase) * Math.min(1, pace * 5);
		back = Math.clamp(back + backs, -0.02, 1.2);
		side = Math.clamp(side + sides, -1.2, 1.2);
		if (back <= -0.02 && backs < 0) {
			// It has hit the back it hangs on.
			backs *= -0.35;
		}
		if (scene.age() % 2 != 0) {
			return;
		}
		boolean low = player.isCrouching();
		Vec3 top = ahead.scale(-BACK - (low ? 0.12 : 0)).add(0, TOP - (low ? 0.26 : 0), 0);
		Vec3 way = ahead.scale(-Math.sin(back)).add(right.scale(Math.sin(side))).add(0, -Math.cos(back) * Math.cos(side), 0).normalize();
		scene.tween(cord, Xf.at(top.add(way.scale(CORD / 2))).aim(way.x, way.y, way.z).scale(0.025f, 0.025f, (float) CORD).centered(), 2);
		scene.tween(bob, Xf.at(top.add(way.scale(CORD))).rotate(new Quaternionf().rotationTo(0, -1, 0, (float) way.x, (float) way.y, (float) way.z)).scale(0.42f), 2);
	}
}
