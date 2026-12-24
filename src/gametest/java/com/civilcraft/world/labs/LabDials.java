package com.civilcraft.world.labs;

import com.civilcraft.world.copies.Copy;
import java.util.Set;
import net.fabricmc.fabric.api.client.gametest.v1.context.ClientGameTestContext;
import net.fabricmc.fabric.api.client.gametest.v1.context.TestServerContext;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Goes to a wrecked lab for a test and works its desk the way somebody sitting at it does. */
public final class LabDials {
	private LabDials() {
	}

	static Labs.Lab lab(String key) {
		return Labs.all().stream().filter(lab -> lab.key.equals(key)).findFirst().orElseThrow();
	}

	/** The doorway in that lab. */
	public static Door door(String key) {
		return Doors.all().stream().filter(door -> door.id.equals(lab(key).door)).findFirst().orElseThrow();
	}

	/** Goes to the first lab of the world that finds ground and says which it was. */
	public static String reachAny(ClientGameTestContext context, TestServerContext server) {
		for (String key : server.computeOnServer(s -> Labs.all().stream().map(lab -> lab.key).toList())) {
			if (reach(context, server, key)) {
				return key;
			}
		}
		throw new AssertionError("Not one lab of this world found ground");
	}

	/** Goes where a lab is due and waits for it to go up, and goes after it when it moves on. False when it found no ground. */
	static boolean reach(ClientGameTestContext context, TestServerContext server, String key) {
		int moved = -1;
		for (int waited = 0; waited < 4000; waited += 10) {
			if (server.computeOnServer(s -> lab(key).gaveUp || lab(key).built && lab(key).door != null)) {
				break;
			}
			int now = server.computeOnServer(s -> lab(key).moved);
			if (now != moved) {
				moved = now;
				server.runOnServer(s -> {
					ServerPlayer player = s.getPlayerList().getPlayers().getFirst();
					player.teleportTo(s.overworld(), lab(key).x + 0.5, 180, lab(key).z + 0.5, Set.of(), 0, 60, true);
					player.getAbilities().flying = player.getAbilities().mayfly;
					player.onUpdateAbilities();
				});
			}
			context.waitTicks(10);
		}
		return server.computeOnServer(s -> lab(key).built && lab(key).door != null);
	}

	/** What the desk has against it, or null when the ring turns to that copy. */
	public static @Nullable String dial(ServerPlayer player, Door door, Copy copy) {
		return Doors.dial(player, door, copy);
	}

	public static void sit(ServerPlayer player, Door door) {
		new DeskMenu(player, null, door).open();
	}

	/** Puts them on the floor in front of the ring, {@code away} blocks off and looking into it. */
	public static void stand(ServerPlayer player, Door door, double away) {
		look(player, door, away, 0.1 - door.opening());
	}

	/** Puts them {@code away} blocks in front of the ring and {@code up} over its middle, looking at it. */
	static void look(ServerPlayer player, Door door, double away, double up) {
		Vec3 film = door.film();
		Vec3 at = film.add(door.axis().scale(away)).add(0, up, 0);
		float yaw = (float) Math.toDegrees(Math.atan2(at.x - film.x, film.z - at.z));
		float pitch = up > 2 ? (float) Math.toDegrees(Math.atan2(up, away)) : 0;
		if (up > 2) {
			player.getAbilities().flying = true;
			player.onUpdateAbilities();
		}
		player.teleportTo(player.level(), at.x, at.y, at.z, Set.of(), yaw, pitch, true);
	}
}
