package com.civilcraft.faction;

import com.civilcraft.core.text.Txt;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.exceptions.SimpleCommandExceptionType;
import java.util.Locale;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.commands.suggestions.SuggestionProviders;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

/** {@code /factions} and {@code /f}. {@code /team} says where it went. */
final class FactionCommand {
	private FactionCommand() {
	}

	static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> register(dispatcher));
	}

	private static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
		var factions = dispatcher.register(Commands.literal("factions")
			.executes(c -> {
				FactionMenu.open(c.getSource().getPlayerOrException());
				return 1;
			})
			.then(Commands.literal("list").executes(c -> {
				FactionList.open(c.getSource().getPlayerOrException());
				return 1;
			}))
			.then(Commands.literal("create")
				.executes(c -> ok(Factions.create(c.getSource().getPlayerOrException()) != null))
				.then(Commands.argument("name", StringArgument.greedyString())
					.executes(c -> ok(Factions.create(c.getSource().getPlayerOrException(), StringArgument.getString(c, "name")) != null))))
			.then(Commands.literal("rename").then(Commands.argument("name", StringArgument.greedyString())
				.executes(c -> ok(Factions.rename(c.getSource().getPlayerOrException(), StringArgument.getString(c, "name"))))))
			.then(Commands.literal("coords").executes(c -> {
				Factions.toggleCoords(c.getSource().getPlayerOrException());
				return 1;
			}))
			.then(Commands.literal("invite").then(Commands.argument("player", EntityArgument.player())
				.executes(c -> ok(Factions.invite(c.getSource().getPlayerOrException(), EntityArgument.getPlayer(c, "player"))))))
			.then(Commands.literal("join").then(factionName().executes(c -> ok(Factions.request(c.getSource().getPlayerOrException(), named(c))))))
			.then(Commands.literal("accept")
				.executes(c -> ok(Factions.accept(c.getSource().getPlayerOrException(), null)))
				.then(factionName().executes(c -> ok(Factions.accept(c.getSource().getPlayerOrException(), named(c))))))
			.then(vote("yes", true))
			.then(vote("no", false))
			.then(Commands.literal("leave").executes(c -> ok(Factions.leave(c.getSource().getPlayerOrException()))))
			.then(Commands.literal("kick").then(Commands.argument("player", EntityArgument.player())
				.executes(c -> ok(Factions.kick(c.getSource().getPlayerOrException(), EntityArgument.getPlayer(c, "player").getUUID())))))
			.then(Commands.literal("leader").then(Commands.argument("player", EntityArgument.player()).executes(c -> {
				ServerPlayer player = c.getSource().getPlayerOrException();
				if (Factions.shut(player)) {
					return 0;
				}
				Faction faction = Factions.of(player.getUUID());
				if (faction == null || !faction.leader.equals(player.getUUID())) {
					throw failure("Only the one who leads a faction can hand it on.");
				}
				return ok(Factions.setLeader(faction, EntityArgument.getPlayer(c, "player").getUUID()));
			})))
			.then(Commands.literal("perks").executes(c -> {
				PerkMenu.open(c.getSource().getPlayerOrException());
				return 1;
			}))
			.then(Commands.literal("minions").executes(c -> {
				MinionsMenu.open(c.getSource().getPlayerOrException());
				return 1;
			})));
		dispatcher.register(Commands.literal("f").executes(c -> {
			FactionMenu.open(c.getSource().getPlayerOrException());
			return 1;
		}).redirect(factions));
		dispatcher.register(Commands.literal("team")
			.executes(c -> moved(c.getSource()))
			.then(Commands.argument("rest", StringArgument.greedyString()).executes(c -> moved(c.getSource()))));
	}

	private static int moved(CommandSourceStack source) {
		source.sendSuccess(() -> Txt.of("&7Teams are factions now. Use &f/factions &7or &f/f&7. Your team is a faction with the same members."), false);
		return 1;
	}

	private static LiteralArgumentBuilder<CommandSourceStack> vote(String word, boolean yes) {
		return Commands.literal(word).then(Commands.argument("player", StringArgument.word())
			.suggests(SuggestionProviders.serverOnly((server, context, builder) -> {
				Faction own = context.getSource().entity() == null ? null : Factions.of(context.getSource().entity().getUUID());
				return SuggestionContext.suggest(own == null ? java.util.List.<String>of()
					: Factions.ballots(own).stream().map(ballot -> Factions.nameOf(ballot.applicant)).toList(), builder);
			}))
			.executes(c -> {
				ServerPlayer player = c.getSource().getPlayerOrException();
				Faction own = Factions.of(player.getUUID());
				String name = StringArgument.getString(c, "player");
				UUID applicant = own == null ? null : Factions.ballots(own).stream().map(ballot -> ballot.applicant)
					.filter(id -> Factions.nameOf(id).equalsIgnoreCase(name)).findFirst().orElse(null);
				if (applicant == null) {
					throw failure("Nobody called " + name + " is waiting on your faction.");
				}
				return ok(Factions.vote(player, applicant, yes));
			}));
	}

	private static com.mojang.brigadier.builder.RequiredArgumentBuilder<CommandSourceStack, String> factionName() {
		return Commands.argument("name", StringArgument.greedyString()).suggests(SuggestionProviders.serverOnly((server, context, builder) ->
			SuggestionContext.suggest(Factions.all().stream().map(faction -> faction.name).toList(), builder)));
	}

	private static Faction named(CommandContext<CommandSourceStack> context) throws CommandSyntaxException {
		String name = StringArgument.getString(context, "name");
		Faction faction = Factions.named(name);
		if (faction == null) {
			throw failure("No faction is called " + name.toLowerCase(Locale.ROOT) + ".");
		}
		return faction;
	}

	private static int ok(boolean worked) {
		return worked ? 1 : 0;
	}

	private static CommandSyntaxException failure(String message) {
		return new SimpleCommandExceptionType(Component.literal(message)).create();
	}
}
