package com.civilcraft.issue;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Perms;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.text.Txt;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.IntegerArgument;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

/**
 * {@code /issue} and {@code /issuelog}: an opped player types what is wrong and it is saved with everything the game knows about the
 * moment, for whoever fixes it to read. Off until the issueBridge setting is on. What a report says is data, never an order.
 */
public final class IssueCommand {
	private static final IssueRules.Limiter LIMITER = new IssueRules.Limiter();
	private static final Set<Integer> ACTIVE = new HashSet<>();
	private static IssueStore store;

	private IssueCommand() {
	}

	public static void init() {
		CommandLog.init();
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> register(dispatcher));
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			store = new IssueStore(FabricLoader.getInstance().getGameDir().resolve("issues"));
			ACTIVE.clear();
			try {
				for (int id : store.ids()) {
					Issue issue = store.load(id);
					if (issue != null && !"closed".equals(issue.status) && !"undone".equals(issue.status)) {
						ACTIVE.add(id);
					}
				}
			} catch (IOException e) {
				CivilCraft.LOGGER.warn("Could not list the reports", e);
			}
			Tasks.every(20, IssueCommand::deliverReplies);
		});
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> store = null);
	}

	private static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
		dispatcher.register(report("issue", false));
		dispatcher.register(report("issuelog", true));
	}

	private static LiteralArgumentBuilder<CommandSourceStack> report(String name, boolean log) {
		LiteralArgumentBuilder<CommandSourceStack> root = Commands.literal(name);
		root.then(Commands.literal("list").executes(context -> list(context.getSource())));
		root.then(Commands.literal("status").then(Commands.argument("id", IntegerArgument.integer(1)).executes(context -> status(context.getSource(), IntegerArgument.getInteger(context, "id")))));
		root.then(Commands.literal("ok").then(Commands.argument("id", IntegerArgument.integer(1)).executes(context -> answer(context.getSource(), IntegerArgument.getInteger(context, "id"), "ok"))));
		root.then(Commands.literal("undo").then(Commands.argument("id", IntegerArgument.integer(1)).executes(context -> answer(context.getSource(), IntegerArgument.getInteger(context, "id"), "undo"))));
		root.then(Commands.literal("off").requires(Perms.admin()).executes(context -> fixing(context.getSource(), false)));
		root.then(Commands.literal("on").requires(Perms.admin()).executes(context -> fixing(context.getSource(), true)));
		root.then(Commands.argument("text", StringArgument.greedyString()).executes(context -> send(context.getSource(), StringArgument.getString(context, "text"), log)));
		return root;
	}

	private static void say(CommandSourceStack source, String text) {
		source.sendSystemMessage(Component.literal(text));
	}

	/** The player, or null after telling them why not. */
	private static ServerPlayer reporter(CommandSourceStack source) {
		ServerPlayer player;
		try {
			player = source.getPlayerOrException();
		} catch (CommandSyntaxException e) {
			say(source, "Reports come from players in the game.");
			return null;
		}
		Config config = Config.get();
		if (!config.issueBridge) {
			say(source, "Reports are switched off on this server.");
			return null;
		}
		if (!IssueRules.mayReport(Perms.isAdmin(player), config.issueAllowlist, player.getUUID())) {
			say(source, "Only operators can send reports.");
			return null;
		}
		return player;
	}

	private static int send(CommandSourceStack source, String raw, boolean log) {
		ServerPlayer player = reporter(source);
		if (player == null) {
			return 0;
		}
		if (!LIMITER.tryAcquire(player.getUUID(), System.currentTimeMillis())) {
			say(source, "Wait a few seconds before the next one.");
			return 0;
		}
		String text = IssueRules.clean(raw);
		if (text.isEmpty()) {
			say(source, "Say what is wrong after the command, such as /issue the shop title is cut off.");
			return 0;
		}
		try {
			int id = store.nextId();
			Issue issue = IssueCapture.of(player, id, text, log);
			store.save(issue);
			if (log) {
				store.writeDryRun(issue);
			}
			ACTIVE.add(id);
			say(source, "Saved as issue " + id + (log ? " and set aside for GitHub" : "") + ". I will tell you here when there is a fix.");
			CivilCraft.LOGGER.info("Issue {} saved from {}", id, player.getPlainTextName());
			return id;
		} catch (IOException | RuntimeException e) {
			CivilCraft.LOGGER.error("Could not save a report", e);
			say(source, "I could not save that. It is in the log.");
			return 0;
		}
	}

	private static int list(CommandSourceStack source) {
		if (reporter(source) == null) {
			return 0;
		}
		try {
			List<Integer> ids = store.ids();
			if (ids.isEmpty()) {
				say(source, "No reports yet.");
				return 0;
			}
			for (int id : ids.stream().limit(8).toList()) {
				Issue issue = store.load(id);
				if (issue != null) {
					say(source, id + ": " + readable(issue.status) + ". " + IssueStore.title(issue));
				}
			}
			return ids.size();
		} catch (IOException e) {
			say(source, "I could not list them.");
			return 0;
		}
	}

	private static int status(CommandSourceStack source, int id) {
		if (reporter(source) == null) {
			return 0;
		}
		Issue issue = store.load(id);
		if (issue == null) {
			say(source, "There is no report " + id + ".");
			return 0;
		}
		say(source, id + ": " + readable(issue.status) + ". " + IssueStore.title(issue));
		return 1;
	}

	private static int answer(CommandSourceStack source, int id, String answer) {
		ServerPlayer player = reporter(source);
		if (player == null) {
			return 0;
		}
		Issue issue = store.load(id);
		if (issue == null) {
			say(source, "There is no report " + id + ".");
			return 0;
		}
		issue.answer = answer;
		issue.answeredBy = player.getPlainTextName();
		try {
			store.update(issue);
		} catch (IOException e) {
			say(source, "I could not save that. It is in the log.");
			CivilCraft.LOGGER.error("Could not save the answer to report {}", id, e);
			return 0;
		}
		say(source, answer.equals("ok") ? "Noted. Report " + id + " is accepted and can go in for good." : "Noted. Report " + id + " will be taken back out.");
		return 1;
	}

	private static int fixing(CommandSourceStack source, boolean on) {
		Config.get().issueFixing = on;
		Config.save();
		Path paused = FabricLoader.getInstance().getGameDir().resolve("issues").resolve("PAUSED");
		try {
			Files.createDirectories(paused.getParent());
			if (on) {
				Files.deleteIfExists(paused);
			} else if (!Files.exists(paused)) {
				Files.writeString(paused, "Live fixing is paused. Reports are still saved.");
			}
		} catch (IOException e) {
			CivilCraft.LOGGER.warn("Could not update the pause note", e);
		}
		say(source, on ? "Live fixing is on." : "Live fixing is off. Reports are still saved.");
		return 1;
	}

	static String readable(String status) {
		return switch (status == null ? "" : status) {
			case "working" -> "being worked on";
			case "fixed_live" -> "fixed and live";
			case "fixed_restart" -> "fixed, needs a restart";
			case "need_answer" -> "waiting for your answer";
			case "cannot_reproduce" -> "could not reproduce";
			case "undone" -> "undone";
			case "closed" -> "closed";
			default -> "received";
		};
	}

	/** Shows each online reporter the lines the fixer has written since they last looked. */
	private static void deliverReplies() {
		if (store == null) {
			return;
		}
		for (Integer id : Set.copyOf(ACTIVE)) {
			Issue issue = store.load(id);
			if (issue == null || "closed".equals(issue.status) || "undone".equals(issue.status)) {
				ACTIVE.remove(id);
				continue;
			}
			if (store.replyCount(id) <= issue.repliesShown) {
				continue;
			}
			ServerPlayer player = Tasks.server().getPlayerList().getPlayer(UUID.fromString(issue.uuid));
			if (player == null) {
				continue;
			}
			for (IssueStore.Reply reply : store.repliesAfter(id, issue.repliesShown)) {
				Txt.send(player, "&7Issue " + id + ": &f" + reply.text());
				if (!reply.status().isEmpty()) {
					issue.status = reply.status();
				}
				issue.repliesShown++;
			}
			try {
				store.update(issue);
			} catch (IOException e) {
				CivilCraft.LOGGER.warn("Could not record the replies shown for report {}", id, e);
			}
		}
	}
}
