package com.civilcraft.world.copies.valhalla;

import com.civilcraft.core.Perms;
import com.civilcraft.core.text.Txt;
import com.civilcraft.world.copies.valhalla.Trials.Progress;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.server.level.ServerPlayer;

/** {@code /valhalla trials show|reset|set <player>} for admins. */
final class TrialCommand {
	private TrialCommand() {
	}

	static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("valhalla").requires(Perms.admin())
			.then(Commands.literal("trials")
				.then(Commands.literal("show").then(Commands.argument("player", EntityArgument.player()).executes(c -> show(c.getSource(), EntityArgument.getPlayer(c, "player")))))
				.then(Commands.literal("reset").then(Commands.argument("player", EntityArgument.player()).executes(c -> set(c.getSource(), EntityArgument.getPlayer(c, "player"), 0))))
				.then(Commands.literal("set").then(Commands.argument("player", EntityArgument.player())
					.then(Commands.argument("stage", StringArgument.word())
						.executes(c -> set(c.getSource(), EntityArgument.getPlayer(c, "player"), stage(c.getSource(), StringArgument.getString(c, "stage"))))))))));
	}

	private static int stage(CommandSourceStack source, String word) {
		try {
			return Integer.parseInt(word);
		} catch (NumberFormatException e) {
			return -1;
		}
	}

	private static int show(CommandSourceStack source, ServerPlayer target) {
		Progress p = TrialWorld.progress(target);
		long wait = Math.max(0, p.retryAt - TrialWorld.now(target)) / 20;
		source.sendSuccess(() -> Txt.of("&f" + target.getPlainTextName() + " &7has done &f" + p.stage + " &7of " + Trials.COUNT + " trials."
			+ (p.done() ? "" : " Counter " + p.counter + (p.flag ? ", marked" : "") + (wait > 0 ? ", may retry in " + wait + "s" : ""))), false);
		return 1;
	}

	private static int set(CommandSourceStack source, ServerPlayer target, int stage) {
		if (stage < 0 || stage > Trials.COUNT) {
			source.sendFailure(Txt.of("&cA stage is a number from 0 to " + Trials.COUNT + "."));
			return 0;
		}
		TrialWorld.setStage(target, stage);
		source.sendSuccess(() -> Txt.of("&f" + target.getPlainTextName() + " &7is at trial &f" + stage + "&7."), true);
		return 1;
	}
}
