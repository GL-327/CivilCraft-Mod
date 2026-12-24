package com.civilcraft.tutorial;

import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Clickable;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Display;
import net.minecraft.world.phys.Vec3;

/**
 * The bounty board of the practice yard as the tutorial shows it. The Capitol only marks a wall for it, so the walk hangs a sign there
 * for its one player and lets a click on or near the wall count, whatever the wall is built of.
 */
final class Board {
	private static final float WIDTH = 2f;
	private static final float HEIGHT = 2.4f;

	/** How far out from the middle of the wall the sign hangs, so that the wall does not hide it. */
	private static final double OUT = 0.9;

	private final PrivateScene scene;

	/** {@code towards} is the way from the wall to where people stand and read. */
	Board(ServerPlayer player, Vec3 at, Vec3 towards, boolean bedrock, Runnable used) {
		Vec3 flat = new Vec3(towards.x, 0, towards.z);
		scene = new PrivateScene(player, at.add(flat.lengthSqr() < 1.0E-4 ? Vec3.ZERO : flat.normalize().scale(OUT)).subtract(0, 1, 0));
		TextDisplayElement text = Displays.fullBright(Displays.text(Txt.of("&d&lBounty Board\n&7" + Words.fill("{Use} here", bedrock)), Xf.at(0, 0, 0).scale(1.6f)));
		Displays.billboard(text, Display.BillboardConstraints.CENTER);
		text.setBackground(0xA0101018);
		text.setViewRange(1f);
		scene.add(text, 0, 1.6, 0);
		Clickable.attach(scene.holder(), WIDTH, HEIGHT, (by, attack) -> {
			if (by.getUUID().equals(player.getUUID())) {
				used.run();
			}
		});
	}

	void tick() {
		if (scene.alive()) {
			scene.attach();
			scene.push();
		}
	}

	void stop() {
		scene.destroy();
	}
}
