package com.civilcraft.world.copies.kinds;

import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ability.gather.Worn;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;

/** The two tusks that stand out in front of the shoulders of whoever wears the painted hide. They nod as he walks and go forward when he uses them. */
final class HideTusks {
	private static final Worn WORN = new Worn(HideTusks::wears);
	private static final Map<UUID, HideTusks> ON = new HashMap<>();
	/** How far apart they are from the middle, how high on somebody who stands, how far in front of his back and how large. */
	private static final double SIDE = 0.37, HIGH = 1.33, FRONT = 0.10;
	private static final float SIZE = 0.5f;
	private static final int JAB = 8;

	private final ServerPlayer player;
	private final Scene scene;
	private final DisplayElement[] tusks = new DisplayElement[2];
	private Vec3 before;
	private double phase, pace;
	private int jabbed = -100;

	static void hook() {
		ServerTickEvents.END_SERVER_TICK.register(server -> {
			if (server.getTickCount() % 20 == 9) {
				server.getPlayerList().getPlayers().forEach(player -> WORN.show(player, wears(player), who -> new HideTusks(who).scene));
			}
		});
	}

	private static boolean wears(ServerPlayer player) {
		return !player.isSpectator() && player.isAlive() && !player.isInvisible() && (Crossing.ARMOUR + "_chestplate").equals(CustomItems.idOf(player.getItemBySlot(EquipmentSlot.CHEST)));
	}

	/** Both of them go in. */
	static void jab(ServerPlayer player) {
		HideTusks on = ON.get(player.getUUID());
		if (on != null) {
			on.jabbed = on.scene.age();
		}
	}

	private HideTusks(ServerPlayer player) {
		this.player = player;
		this.before = player.position();
		scene = Scene.on(player).budget(SceneVfx.Kind.COSMETIC, 2).javaOnly();
		for (int i = 0; i < 2; i++) {
			tusks[i] = scene.add(Displays.item(ProcessionSight.stack("hide_tusk", 0xFFFFFF), Xf.identity().scale(0.001f)));
		}
		ON.put(player.getUUID(), this);
		scene.every(2, this::tick);
		scene.onEnd(() -> ON.remove(player.getUUID(), this));
		scene.start();
	}

	private void tick() {
		Vec3 here = player.position();
		double gone = here.subtract(before).horizontalDistance() / 2;
		before = here;
		pace += (Math.min(gone, 0.4) - pace) * 0.4;
		phase += pace * 5.2;
		boolean flat = player.isFallFlying() || player.isVisuallySwimming();
		double yaw = Math.toRadians(player.yBodyRot), t = (scene.age() - jabbed) / (double) JAB, out = t < 0 || t > 1 ? 0 : Math.sin(Math.PI * Math.sqrt(t)) * 0.55;
		Vec3 ahead = new Vec3(-Math.sin(yaw), 0, Math.cos(yaw)), right = new Vec3(-Math.cos(yaw), 0, -Math.sin(yaw));
		double high = flat ? 0.42 : player.isCrouching() ? HIGH - 0.26 : HIGH, front = FRONT + (player.isCrouching() ? 0.14 : 0) + out;
		for (int i = 0; i < 2; i++) {
			int side = i == 0 ? 1 : -1;
			// They point a little apart, and each goes up as the arm under it goes back.
			double nod = 0.5 * pace * Math.sin(phase + (side > 0 ? 0 : Math.PI)) - out * 0.35;
			Quaternionf turn = new Quaternionf().rotationY((float) (Math.PI - yaw - side * 0.10)).rotateX((float) (nod + 0.06));
			scene.tween(tusks[i], Xf.at(right.scale(side * SIDE).add(ahead.scale(front)).add(0, high, 0)).rotate(turn).scale(SIZE), 2);
		}
	}
}
