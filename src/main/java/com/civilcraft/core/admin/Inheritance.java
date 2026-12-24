package com.civilcraft.core.admin;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Ids;
import com.civilcraft.core.Perms;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.gui.TextInput;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.level.PlayerLevels;
import com.civilcraft.research.Research;
import com.civilcraft.research.ResearchNode;
import com.civilcraft.research.ResearchTree;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.CopyLog;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.builder.ArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.exceptions.DynamicCommandExceptionType;
import com.mojang.brigadier.exceptions.SimpleCommandExceptionType;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collection;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.OptionalLong;
import java.util.UUID;
import java.util.function.BiPredicate;
import java.util.function.Function;
import java.util.stream.Stream;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.GameProfileArgument;
import net.minecraft.commands.arguments.IdentifierArgument;
import net.minecraft.commands.arguments.IntegerArgument;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.commands.suggestions.SuggestionProviders;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.players.NameAndId;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.stats.Stats;
import net.minecraft.util.Prediction;
import net.minecraft.world.item.ItemStack;
import org.jspecify.annotations.Nullable;

/**
 * What an admin leaves to somebody: an item or coins that are theirs the moment they have done a certain thing.
 * {@code /cca inheritance <player> item <item> <count> <when>} and {@code /cca inheritance <player> coins <amount> <when>}.
 * It waits as long as it has to, also while they are offline, and is given once.
 */
public final class Inheritance {
	/** How often everybody online is looked at, in ticks. */
	private static final int EVERY = 20;
	/** How long somebody has to be on the server before anything is given to them, so that they see it come. */
	private static final int SETTLED = 100;
	private static final int MOST_ITEMS = 2304;
	/** Stands for every copy in place of one label. */
	private static final String ANY = "any";
	private static final long TICKS_AN_HOUR = 72_000;

	private static final DynamicCommandExceptionType UNKNOWN_ITEM = new DynamicCommandExceptionType(id -> Component.literal("There is no item '" + id + "'."));
	private static final DynamicCommandExceptionType UNKNOWN_SKILL = new DynamicCommandExceptionType(id -> Component.literal("There is no skill '" + id + "'."));
	private static final DynamicCommandExceptionType UNKNOWN_COPY = new DynamicCommandExceptionType(id -> Component.literal("There is no copy '" + id + "'. Use a label such as B7 or the word any."));
	private static final DynamicCommandExceptionType UNKNOWN_RESEARCH = new DynamicCommandExceptionType(id -> Component.literal("There is no research '" + id + "'."));
	private static final SimpleCommandExceptionType BAD_AMOUNT = new SimpleCommandExceptionType(Component.literal("Enter a whole amount above 0, such as 1500, 1.5k or 2m."));

	private static final JsonStore<Book> STORE = JsonStore.open("inheritances.json", Book.class, Book::new);

	/** Everything that still waits for somebody. */
	static final class Book {
		int last;
		Map<UUID, List<Gift>> heirs = new LinkedHashMap<>();
	}

	static final class Gift {
		int number;
		/** Who it is for, by the name they had when it was written down. */
		String heir = "";
		/** An item as {@link CustomItems#resolve} reads it. Empty for coins. */
		String item = "";
		/** How many of the item, or how many coins. */
		long amount;
		@Nullable When when;
		/** The skill, copy or research it is about. Empty where a number says it all. */
		String what = "";
		long level;
		/** They have come online since it was written down. */
		boolean joined;
	}

	/** What has to be true. Each is asked once a second for everybody it waits for, so it may only look things up. */
	enum When {
		FILE_LEVEL((player, gift) -> PlayerLevels.level(player) >= gift.level,
			gift -> "their file reaches level " + gift.level, gift -> "Your file reached level " + gift.level + "."),
		SKILL_LEVEL((player, gift) -> Skill.byId(gift.what) instanceof Skill skill && Skills.level(player, skill) >= gift.level,
			gift -> "their " + skill(gift) + " reaches level " + gift.level, gift -> "Your " + skill(gift) + " reached level " + gift.level + "."),
		IN_COPY((player, gift) -> Copies.of(player.level()) instanceof Copy here && (gift.what.equals(ANY) || here.label.equals(gift.what)),
			gift -> "they are in " + copy(gift), gift -> "You found your way into " + copy(gift) + "."),
		KEEPER_BEATEN((player, gift) -> Copies.all().stream().anyMatch(copy -> (gift.what.equals(ANY) || copy.label.equals(gift.what)) && CopyLog.hasBeaten(player, copy)),
			gift -> "they have beaten the keeper of " + copy(gift), gift -> "You beat the keeper of " + copy(gift) + "."),
		RESEARCH((player, gift) -> Research.unlocked(player, gift.what),
			gift -> "they have researched " + research(gift), gift -> "You finished the research " + research(gift) + "."),
		COINS_CARRIED((player, gift) -> Coins.purse(player.getUUID()) >= gift.level,
			gift -> "they carry " + Txt.num(gift.level) + " coins", gift -> "You carried " + Txt.num(gift.level) + " coins."),
		HOURS_PLAYED((player, gift) -> player.getStats().getValue(Stats.CUSTOM.get(Stats.PLAY_TIME)) >= gift.level * TICKS_AN_HOUR,
			gift -> "they have played for " + hours(gift), gift -> "You have played for " + hours(gift) + "."),
		NEXT_JOIN((player, gift) -> gift.joined,
			gift -> "they come online again", gift -> "You came back.");

		private final BiPredicate<ServerPlayer, Gift> met;
		/** Follows "once" in what the admin reads. */
		private final Function<Gift, String> told;
		/** What the heir reads when it comes. */
		private final Function<Gift, String> done;

		When(BiPredicate<ServerPlayer, Gift> met, Function<Gift, String> told, Function<Gift, String> done) {
			this.met = met;
			this.told = told;
			this.done = done;
		}

		private static String skill(Gift gift) {
			return Skill.byId(gift.what) instanceof Skill skill ? skill.displayName : gift.what;
		}

		private static String copy(Gift gift) {
			return Copies.byLabel(gift.what) instanceof Copy copy ? copy.title() : "a copy";
		}

		private static String research(Gift gift) {
			return ResearchTree.get(gift.what) instanceof ResearchNode node ? node.name() : gift.what;
		}

		private static String hours(Gift gift) {
			return gift.level == 1 ? "an hour" : gift.level + " hours";
		}
	}

	private Inheritance() {
	}

	static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> register(dispatcher));
		ServerPlayConnectionEvents.JOIN.register((handler, sender, server) -> joined(handler.player));
		Tasks.every(EVERY, () -> {
			if (!STORE.get().heirs.isEmpty()) {
				Tasks.server().getPlayerList().getPlayers().stream().filter(player -> player.tickCount >= SETTLED).toList().forEach(Inheritance::look);
			}
		});
	}

	private static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
		dispatcher.register(Commands.literal("cca").then(Commands.literal("inheritance").requires(Perms.admin())
			.executes(c -> list(c.getSource(), null))
			.then(Commands.argument("player", GameProfileArgument.gameProfile())
				.executes(c -> list(c.getSource(), GameProfileArgument.getGameProfiles(c, "player")))
				.then(Commands.literal("item").then(Commands.argument("item", IdentifierArgument.id())
					.suggests(SuggestionProviders.serverOnly((server, context, builder) -> SuggestionContext.suggestResource(items(), builder)))
					.then(when(Commands.argument("count", IntegerArgument.integer(1, MOST_ITEMS)), false))))
				.then(Commands.literal("coins").then(when(Commands.argument("amount", StringArgument.word()), true)))
				.then(Commands.literal("remove").then(Commands.argument("number", IntegerArgument.integer(1))
					.executes(c -> remove(c.getSource(), GameProfileArgument.getGameProfiles(c, "player"), IntegerArgument.getInteger(c, "number"))))))));
	}

	/** Hangs everything it can wait for onto the last word of what is left. */
	private static <T extends ArgumentBuilder<CommandSourceStack, T>> T when(T node, boolean coins) {
		return node
			.then(number(When.FILE_LEVEL, "level", coins))
			.then(Commands.literal("skill_level").then(Commands.argument("skill", StringArgument.word())
				.suggests(SuggestionProviders.serverOnly((server, context, builder) -> SuggestionContext.suggest(Arrays.stream(Skill.values()).map(skill -> skill.id), builder)))
				.then(Commands.argument("level", IntegerArgument.integer(1))
					.executes(c -> leave(c, coins, When.SKILL_LEVEL, skill(c), IntegerArgument.getInteger(c, "level"))))))
			.then(inCopy(When.IN_COPY, coins))
			.then(inCopy(When.KEEPER_BEATEN, coins))
			.then(Commands.literal("research").then(Commands.argument("research", StringArgument.word())
				.suggests(SuggestionProviders.serverOnly((server, context, builder) -> SuggestionContext.suggest(ResearchTree.all().stream().map(ResearchNode::id), builder)))
				.executes(c -> leave(c, coins, When.RESEARCH, research(c), 0))))
			.then(number(When.COINS_CARRIED, "coins", coins))
			.then(number(When.HOURS_PLAYED, "hours", coins))
			.then(Commands.literal("next_join").executes(c -> leave(c, coins, When.NEXT_JOIN, "", 0)));
	}

	private static ArgumentBuilder<CommandSourceStack, ?> number(When when, String word, boolean coins) {
		return Commands.literal(when.name().toLowerCase(Locale.ROOT)).then(Commands.argument(word, IntegerArgument.integer(1))
			.executes(c -> leave(c, coins, when, "", IntegerArgument.getInteger(c, word))));
	}

	private static ArgumentBuilder<CommandSourceStack, ?> inCopy(When when, boolean coins) {
		return Commands.literal(when.name().toLowerCase(Locale.ROOT)).then(Commands.argument("copy", StringArgument.word())
			.suggests(SuggestionProviders.serverOnly((server, context, builder) -> SuggestionContext.suggest(
				Stream.concat(Stream.of(ANY), Copies.all().stream().map(copy -> copy.label)), builder)))
			.executes(c -> leave(c, coins, when, copy(c), 0)));
	}

	/** Every item there is, the game's own first. */
	private static Stream<Identifier> items() {
		return Stream.concat(BuiltInRegistries.ITEM.keySet().stream().filter(id -> id.getNamespace().equals(Identifier.DEFAULT_NAMESPACE)),
			CustomItems.all().stream().map(CustomItem::id).map(Ids::of));
	}

	/** What is kept for the item that was typed. {@code diamond} is the game's own and a name the game does not have is looked for among ours. */
	private static String item(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
		Identifier typed = IdentifierArgument.getId(c, "item");
		String id = typed.getNamespace().equals(Identifier.DEFAULT_NAMESPACE) && BuiltInRegistries.ITEM.containsKey(typed) ? typed.toString() : typed.getPath();
		if (!CustomItems.exists(id) || CustomItems.resolve(id, 1).isEmpty()) {
			throw UNKNOWN_ITEM.create(typed);
		}
		return id;
	}

	private static String skill(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
		String typed = StringArgument.getString(c, "skill").toLowerCase(Locale.ROOT);
		if (Skill.byId(typed) == null) {
			throw UNKNOWN_SKILL.create(typed);
		}
		return typed;
	}

	private static String copy(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
		String typed = StringArgument.getString(c, "copy");
		if (typed.equalsIgnoreCase(ANY)) {
			return ANY;
		}
		Copy copy = Copies.byLabel(typed);
		if (copy == null) {
			throw UNKNOWN_COPY.create(typed);
		}
		return copy.label;
	}

	private static String research(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
		String typed = StringArgument.getString(c, "research");
		if (ResearchTree.get(typed) == null) {
			throw UNKNOWN_RESEARCH.create(typed);
		}
		return typed;
	}

	private static long coins(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
		OptionalLong amount = TextInput.parseAmount(StringArgument.getString(c, "amount"));
		if (amount.isEmpty() || amount.getAsLong() <= 0) {
			throw BAD_AMOUNT.create();
		}
		return amount.getAsLong();
	}

	private static int leave(CommandContext<CommandSourceStack> c, boolean coins, When when, String what, long level) throws CommandSyntaxException {
		String item = coins ? "" : item(c);
		long amount = coins ? coins(c) : IntegerArgument.getInteger(c, "count");
		Collection<NameAndId> heirs = GameProfileArgument.getGameProfiles(c, "player");
		Book book = STORE.get();
		for (NameAndId heir : heirs) {
			Gift gift = new Gift();
			gift.number = ++book.last;
			gift.heir = heir.name();
			gift.item = item;
			gift.amount = amount;
			gift.when = when;
			gift.what = what;
			gift.level = level;
			book.heirs.computeIfAbsent(heir.id(), id -> new ArrayList<>()).add(gift);
			ServerPlayer online = Tasks.server().getPlayerList().getPlayer(heir.id());
			String now = online != null && when.met.test(online, gift) ? " &7That is so already, so it goes to them now." : "";
			c.getSource().sendSuccess(() -> Txt.of("&aWritten down as &f#" + gift.number + "&a: " + line(gift) + "&a." + now), true);
		}
		STORE.markDirty();
		return heirs.size();
	}

	private static int list(CommandSourceStack source, @Nullable Collection<NameAndId> of) {
		List<Gift> waiting = STORE.get().heirs.entrySet().stream().filter(entry -> of == null || of.stream().anyMatch(who -> who.id().equals(entry.getKey())))
			.flatMap(entry -> entry.getValue().stream()).sorted(Comparator.comparingInt(gift -> gift.number)).toList();
		if (waiting.isEmpty()) {
			source.sendSystemMessage(Txt.of("&7No inheritance is waiting" + (of == null ? "." : " for them.")));
			return 0;
		}
		source.sendSystemMessage(Txt.of("&6Inheritances that are waiting"));
		waiting.forEach(gift -> source.sendSystemMessage(Txt.of("&8#" + gift.number + " " + line(gift))));
		source.sendSystemMessage(Txt.of("&8Take one back with /cca inheritance <player> remove <number>"));
		return waiting.size();
	}

	private static int remove(CommandSourceStack source, Collection<NameAndId> of, int number) {
		Book book = STORE.get();
		for (NameAndId heir : of) {
			List<Gift> waiting = book.heirs.getOrDefault(heir.id(), List.of());
			Gift gift = waiting.stream().filter(each -> each.number == number).findFirst().orElse(null);
			if (gift != null) {
				strike(book, heir.id(), gift);
				source.sendSuccess(() -> Txt.of("&aTaken back: " + line(gift) + "&a."), true);
				return 1;
			}
		}
		source.sendFailure(Component.literal("No inheritance #" + number + " is waiting for them."));
		return 0;
	}

	private static void strike(Book book, UUID heir, Gift gift) {
		List<Gift> waiting = book.heirs.get(heir);
		waiting.remove(gift);
		if (waiting.isEmpty()) {
			book.heirs.remove(heir);
		}
		STORE.markDirty();
	}

	/** The number of the one written down last. */
	static int last() {
		return STORE.get().last;
	}

	private static void joined(ServerPlayer player) {
		List<Gift> waiting = STORE.get().heirs.get(player.getUUID());
		if (waiting != null) {
			waiting.forEach(gift -> gift.joined = true);
			STORE.markDirty();
		}
	}

	/** Gives somebody whatever has come free for them. */
	static void look(ServerPlayer player) {
		Book book = STORE.get();
		List<Gift> waiting = book.heirs.get(player.getUUID());
		if (waiting == null || !player.isAlive() || player.isSpectator()) {
			return;
		}
		for (Gift gift : List.copyOf(waiting)) {
			if (gift.when != null && gift.when.met.test(player, gift)) {
				// Off the list first. Whatever goes wrong after this, nobody is given the same thing every second.
				strike(book, player.getUUID(), gift);
				give(player, gift);
			}
		}
	}

	private static void give(ServerPlayer player, Gift gift) {
		String what = gift(gift);
		try {
			if (gift.item.isEmpty()) {
				Coins.give(player.getUUID(), gift.amount, Reason.ADMIN, "inheritance #" + gift.number);
			} else {
				for (long left = gift.amount; left > 0;) {
					ItemStack stack = CustomItems.resolve(gift.item, 1);
					stack.setCount((int) Math.min(left, stack.getMaxStackSize()));
					left -= stack.getCount();
					player.getInventory().placeItemBackInInventory(stack, Prediction.SERVER_ONLY);
				}
			}
		} catch (IllegalArgumentException e) {
			CivilCraft.LOGGER.warn("Inheritance #{} for {} could not be given: {}", gift.number, player.getPlainTextName(), e.getMessage());
			return;
		}
		CivilCraft.LOGGER.info("Inheritance #{} went to {}: {}", gift.number, player.getPlainTextName(), what);
		Txt.title(player, "&6An inheritance", "&f" + what, 10, 60, 20);
		Txt.send(player, "&6An inheritance has come to you: &f" + what + "&6. &7" + gift.when.done.apply(gift));
		Sfx.playTo(player, SoundEvents.PLAYER_LEVELUP, 0.8f, 1.1f);
	}

	/** One of them in a line, such as "3 x Diamond for Steve once their file reaches level 10". */
	private static String line(Gift gift) {
		return "&f" + gift(gift) + " &7for &f" + gift.heir + " &7once " + (gift.when == null ? "something happens that this build does not know" : gift.when.told.apply(gift));
	}

	private static String gift(Gift gift) {
		if (gift.item.isEmpty()) {
			return Txt.num(gift.amount) + (gift.amount == 1 ? " coin" : " coins");
		}
		return gift.amount + " x " + (CustomItems.exists(gift.item) ? CustomItems.resolve(gift.item, 1).getHoverName().getString() : gift.item);
	}
}
