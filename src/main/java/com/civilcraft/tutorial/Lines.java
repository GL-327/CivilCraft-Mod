package com.civilcraft.tutorial;

import com.civilcraft.core.Perms;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.hud.ActionBar;
import com.civilcraft.core.text.Txt;
import com.civilcraft.issue.IssueRules;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;

/** How the tutorial speaks: a line in chat under its own name and a short one over the hotbar. It is nobody's voice, so the helper may rest. */
final class Lines {
	static final String PREFIX = "&b[Tutorial] &f";
	/** Longer than the time between two looks, so the line over the hotbar does not blink. */
	private static final int HINT_TICKS = 24;

	private Lines() {
	}

	/** The line with the player's name, the prize, the way to report a fault and the words of their platform filled in. */
	static String fill(ServerPlayer player, String text, String prize) {
		return Words.fill(text.replace("{name}", player.getPlainTextName()).replace("{prize}", prize).replace("{issue}", issue(mayReport(player))), Viewers.bedrock(player));
	}

	static String issue(boolean mayReport) {
		return mayReport ? "If something looks broken, type /issue and what happened." : "If something looks broken, tell whoever runs the server.";
	}

	/** Whether /issue takes reports from this player. It is off by default and for operators only. */
	static boolean mayReport(ServerPlayer player) {
		Config config = Config.get();
		return config.issueBridge && IssueRules.mayReport(Perms.isAdmin(player), config.issueAllowlist, player.getUUID());
	}

	static void say(ServerPlayer player, String text) {
		player.sendSystemMessage(Component.empty().append(Txt.of(PREFIX)).append(Component.literal(text)));
		Sfx.playTo(player, SoundEvents.PLAYER_LEVELUP, 0.25f, 1.7f);
	}

	/** The line over the hotbar. It gives way to whatever else wants to be read there. */
	static void hint(ServerPlayer player, String text) {
		ActionBar.whisper(player, Txt.of("&b" + text), HINT_TICKS);
	}
}
