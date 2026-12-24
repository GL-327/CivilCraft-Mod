package com.civilcraft.world.copies;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.research.Research;
import com.civilcraft.vfx.Sfx;
import java.util.List;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;

/** The two things in a copy that are found by walking to them: its subject and its thin point. What is found goes on the file. */
public final class Finds {
	/** How near the subject somebody has to stand to have found it. */
	static final int SUBJECT_REACH = 20;
	static final int SUBJECT_HEIGHT = 16;
	/** How near the chip has to be to a thin point nobody here has found before it reads anything, and before it reads a lot. */
	static final int THIN = 128;
	static final int VERY_THIN = 40;

	private Finds() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(20, Finds::tick));
	}

	private static void tick() {
		for (Copy copy : CopyWorlds.loaded()) {
			ServerLevel level = CopyWorlds.level(copy);
			if (level.players().isEmpty()) {
				continue;
			}
			BlockPos subject = CopyWorlds.sites(copy).subject();
			if (subject == null) {
				continue;
			}
			for (ServerPlayer player : level.players()) {
				if (!player.isSpectator() && reached(player.getX(), player.getY(), player.getZ(), subject)
					&& CopyLog.note(player, CopyLog.of(player).subjects, copy)) {
					Txt.title(player, copy.tint() + copy.name, "&7You found what it was made from", 10, 70, 20);
					Txt.send(player, "&8" + copy.paperwork());
					Sfx.playTo(player, SoundEvents.AMETHYST_BLOCK_RESONATE, 1, 0.7f);
					Research.autoResearch(player);
				}
			}
		}
	}

	/** Whether somebody at a spot is standing at the subject. */
	static boolean reached(double x, double y, double z, BlockPos subject) {
		return Math.hypot(x - subject.getX() - 0.5, z - subject.getZ() - 0.5) <= SUBJECT_REACH && Math.abs(y - subject.getY()) <= SUBJECT_HEIGHT;
	}

	/** Everyone who held a thin point gets it on their file, and learns what the next copy on the line was made from. */
	public static void heldThinPoint(Copy copy, List<ServerPlayer> held) {
		Copy next = Copies.next(copy);
		for (ServerPlayer player : held) {
			if (!CopyLog.note(player, CopyLog.of(player).thin, copy)) {
				continue;
			}
			if (next == null) {
				Txt.send(player, "&3The thin point is on your file. &7It leads nowhere. Nothing was taken from here.");
			} else {
				Txt.send(player, "&3The thin point is on your file. &7Something was taken from here: &f" + next.paperwork());
			}
			Research.autoResearch(player);
		}
	}

	/** What the chip adds while somebody is near a thin point they have not found, or nothing. */
	public static String chip(ServerPlayer player) {
		Copy copy = Copies.of(player.level());
		if (copy == null || copy.uncounted() || !CopyWorlds.isOpen(copy) || CopyLog.foundThinPoint(player, copy)) {
			return "";
		}
		BlockPos point = CopyWorlds.sites(copy).thinPoint();
		return chip(Math.hypot(player.getX() - point.getX(), player.getZ() - point.getZ()));
	}

	static String chip(double distance) {
		return distance <= VERY_THIN ? " &3| very thin" : distance <= THIN ? " &3| thin" : "";
	}
}
