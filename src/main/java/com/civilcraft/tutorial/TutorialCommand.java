package com.civilcraft.tutorial;

import com.mojang.brigadier.Command;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.function.Consumer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.commands.suggestions.SuggestionProviders;
import net.minecraft.server.level.ServerPlayer;

/**
 * {@code /tutorial} opens the walk's buttons and {@code /guide} the guide. Every button has a word too, so that nobody needs a menu
 * or a click in chat to get on: {@code /tutorial again}, {@code next}, {@code back}, {@code stop} and {@code go}.
 */
final class TutorialCommand {
	private TutorialCommand() {
	}

	static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, buildContext, selection) -> {
			dispatcher.register(Commands.literal("tutorial").executes(run(TutorialMenu::open))
				.then(word("again", Tutorial::go))
				.then(word("next", Tutorial::next))
				.then(word("skip", Tutorial::next))
				.then(word("back", Tutorial::back))
				.then(word("stop", Tutorial::pause))
				.then(word("go", Tutorial::go))
				.then(word("restart", player -> Tutorial.begin(player, Steps.first().id())))
				.then(word("guide", GuideMenu::open)));
			dispatcher.register(Commands.literal("news").executes(run(GuideMenu::news)));
			dispatcher.register(Commands.literal("guide").executes(run(GuideMenu::open))
				.then(Commands.argument("topic", StringArgument.greedyString())
					.suggests(SuggestionProviders.serverOnly((server, context, builder) -> SuggestionContext.suggest(GuideBook.TOPICS.stream().map(GuideBook.Topic::id), builder)))
					.executes(context -> {
						ServerPlayer player = context.getSource().getPlayerOrException();
						GuideBook.Topic topic = GuideBook.find(StringArgument.getString(context, "topic"));
						if (topic == null) {
							GuideMenu.open(player);
						} else {
							GuideMenu.tell(player, topic);
						}
						return 1;
					})));
		});
	}

	private static LiteralArgumentBuilder<CommandSourceStack> word(String word, Consumer<ServerPlayer> does) {
		return Commands.literal(word).executes(run(does));
	}

	private static Command<CommandSourceStack> run(Consumer<ServerPlayer> does) {
		return context -> {
			does.accept(player(context.getSource()));
			return 1;
		};
	}

	private static ServerPlayer player(CommandSourceStack source) throws CommandSyntaxException {
		return source.getPlayerOrException();
	}
}
