package com.civilcraft.tutorial;

import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Display;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * What shows where to go: a bobbing arrow and a ring of light on the ground at the target, seen by this player only, and a line of
 * sparks along the ground from their feet towards it. A Bedrock client draws no block displays and may have no arrow in its letters,
 * so there the arrow is the word HERE, which also hangs on an armour stand's name, and the ring and a column over it are sparks.
 */
final class Pointer {
	private static final int ARROW_COLOUR = 0x55FFFF;
	private static final double TRAIL_REACH = 14;
	private static final double TRAIL_SPACING = 1.3;
	private static final double RING = 1.3;
	private static final int RING_POINTS = 10;
	private static final int COLUMN = 8;

	private @Nullable PrivateScene scene;
	private @Nullable TextDisplayElement arrow;
	private @Nullable Vec3 at;
	private boolean up;

	/** Points at {@code target}, or at nothing for null. Called every few ticks. */
	void update(ServerPlayer player, Anchor.@Nullable Pos target, boolean bedrock) {
		if (target == null) {
			clear();
			return;
		}
		Vec3 spot = new Vec3(target.x(), target.y(), target.z());
		if (scene != null && (!scene.alive() || at == null || at.distanceToSqr(spot) > 0.25)) {
			clear();
		}
		if (scene == null) {
			build(player, spot, bedrock);
		}
		if (scene != null) {
			scene.attach();
			bob(bedrock);
			trail(player, spot);
			if (bedrock) {
				sparks(player, spot);
			}
		}
	}

	private void build(ServerPlayer player, Vec3 spot, boolean bedrock) {
		scene = new PrivateScene(player, spot);
		at = spot;
		TextDisplayElement text = Displays.text(Txt.of(bedrock ? "&b&lHERE" : "&b&l\u25BC"), Xf.at(0, 0, 0).scale(size(bedrock)));
		Displays.fullBright(text);
		Displays.billboard(text, Display.BillboardConstraints.CENTER);
		Displays.glow(text, ARROW_COLOUR);
		text.setBackground(0);
		text.setShadow(true);
		text.setViewRange(1f);
		arrow = scene.add(text, 0, 2.6, 0);
		if (bedrock) {
			scene.add(Phantom.sign(Txt.of("&b&lHere")), 0, 2, 0);
		} else {
			BlockDisplayElement ring = Displays.fullBright(Displays.block(Displays.glass(ARROW_COLOUR), Xf.at(0, 0, 0).scale(2.2f, 0.05f, 2.2f).centered()));
			scene.add(ring, 0, 0.05, 0);
		}
	}

	private static float size(boolean bedrock) {
		return bedrock ? 3.5f : 7f;
	}

	private void bob(boolean bedrock) {
		if (arrow == null || scene == null) {
			return;
		}
		up = !up;
		Displays.tween(arrow, Xf.at(0, up ? 0.5 : 0, 0).scale(size(bedrock)), 5);
		scene.push();
	}

	private static void trail(ServerPlayer player, Vec3 spot) {
		ServerLevel level = player.level();
		Vec3 from = player.position();
		Vec3 way = new Vec3(spot.x - from.x, 0, spot.z - from.z);
		double length = way.length();
		if (length < 3) {
			return;
		}
		Vec3 step = way.normalize().scale(TRAIL_SPACING);
		double reach = Math.min(length - 1.5, TRAIL_REACH);
		Vec3 point = from.add(step.scale(1.5));
		for (double walked = 1.5; walked < reach; walked += TRAIL_SPACING) {
			level.sendParticles(player, ParticleTypes.END_ROD, false, false, point.x, from.y + 0.25, point.z, 1, 0, 0, 0, 0);
			point = point.add(step);
		}
	}

	/** The ring on the ground and a column over it, for a client that draws neither the ring nor much else from far away. */
	private static void sparks(ServerPlayer player, Vec3 spot) {
		ServerLevel level = player.level();
		for (int i = 0; i < RING_POINTS; i++) {
			double a = Math.PI * 2 * i / RING_POINTS;
			level.sendParticles(player, ParticleTypes.HAPPY_VILLAGER, true, false, spot.x + Math.cos(a) * RING, spot.y + 0.2, spot.z + Math.sin(a) * RING, 1, 0, 0, 0, 0);
		}
		for (int i = 0; i < COLUMN; i++) {
			level.sendParticles(player, ParticleTypes.END_ROD, true, false, spot.x, spot.y + 1 + i, spot.z, 1, 0, 0, 0, 0);
		}
	}

	void clear() {
		if (scene != null) {
			scene.destroy();
		}
		scene = null;
		arrow = null;
		at = null;
	}
}
