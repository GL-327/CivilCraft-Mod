package com.civilcraft.world.copies;

import com.civilcraft.core.Perms;
import com.civilcraft.core.text.Txt;
import com.civilcraft.gather.Gathering;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemKind;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import java.util.function.BiConsumer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.IntegerArgument;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.commands.suggestions.SuggestionProviders;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import com.civilcraft.world.copies.piece.PiecePreview;
import java.util.List;
import org.jspecify.annotations.Nullable;

/**
 * {@code /cca copy}: go to one, the next, take a kit from one, open or close it to yourself, jump to its boss's place or a structure, start the boss, mend its
 * way down and set how much it has noticed you.
 */
final class CopiesCommand {
	private CopiesCommand() {
	}

	static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("cca").then(
			Commands.literal("copy").requires(Perms.admin())
				.then(on("go", (player, copy) -> Trips.enter(player, copy)))
				.then(on("open", (player, copy) -> say(player, CopyLog.open(player, copy) ? copy.title() + " is open to you." : "It was open already.")))
				.then(on("close", (player, copy) -> {
					CopyLog.close(player, copy);
					say(player, copy.title() + " is closed to you.");
				}))
				.then(on("boss", (player, copy) -> {
					if (Copies.of(player.level()) != copy) {
						Trips.enter(player, copy);
					}
					CopyState.world(copy).bossDown = 0;
					CopySites.Placed place = CopyWorlds.sites(copy).bossPlace();
					if (place == null) {
						say(player, "Nothing holds this one.");
						return;
					}
					// On the floor and not over it. In some copies whoever is in the air does not come down where they were.
					ServerLevel level = CopyWorlds.level(copy);
					BlockPos at = place.zone("boss");
					level.getChunk(at.getX() >> 4, at.getZ() >> 4);
					for (int up = 0; up < 5 && !level.getBlockState(at).getCollisionShape(level, at).isEmpty(); up++) {
						at = at.above();
					}
					stand(player, level, at);
				}))
				.then(on("repair", (player, copy) -> {
					CopyState.world(copy).downRepaired = true;
					CopyState.changed();
					Gates.redraw(new Gates.Gate(Gates.Kind.DOWN, copy, null));
					say(player, "The way down out of " + copy.title() + " is mended.");
				}))
				.then(on("kit", (player, copy) -> kit(player, copy)))
				.then(on("find", (player, copy) -> {
					CopyLog log = CopyLog.of(player);
					CopyLog.note(player, log.subjects, copy);
					CopyLog.note(player, log.beaten, copy);
					Finds.heldThinPoint(copy, java.util.List.of(player));
					say(player, "The subject, keeper and thin point of " + copy.title() + " are on your file.");
				}))
				.then(on("where", (player, copy) -> {
					if (!CopyWorlds.isOpen(copy)) {
						say(player, copy.title() + " is not loaded. Go there first.");
						return;
					}
					CopySites sites = CopyWorlds.sites(copy);
					say(player, copy.paperwork());
					say(player, "Subject " + spot(sites.subject()) + ", thin point " + spot(sites.thinPoint()) + ", post " + spot(sites.post()));
					say(player, "Open to you: " + CopyAccess.state(player, copy).name().toLowerCase(java.util.Locale.ROOT));
					CopyAccess.needs(player, copy).forEach(need -> say(player, (need.met() ? "&a" : "&c") + need.text()));
				}))
				.then(Commands.literal("next").executes(c -> {
					ServerPlayer player = c.getSource().getPlayerOrException();
					Copy here = Copies.of(player.level());
					Copy to = after(here, Copies.all(), Copies.first());
					if (to == null) {
						say(player, "That was the last one. Nothing is further down.");
						return 0;
					}
					Trips.enter(player, to);
					say(player, "On to " + to.title() + ".");
					return 1;
				}))
				.then(Commands.literal("openall").executes(c -> {
					ServerPlayer player = c.getSource().getPlayerOrException();
					Copies.all().forEach(copy -> CopyLog.open(player, copy));
					say(player, "Every copy is open to you.");
					return 1;
				}))
				.then(Commands.literal("site").executes(c -> {
					ServerPlayer player = c.getSource().getPlayerOrException();
					Copy copy = Copies.of(player.level());
					if (copy == null) {
						say(player, "You are not in a copy.");
						return 0;
					}
					CopySites.Placed next = CopyWorlds.sites(copy).nearest(player.getBlockX(), player.getBlockZ(),
						placed -> Math.hypot(placed.middleX() - player.getX(), placed.middleZ() - player.getZ()) > 60);
					if (next == null) {
						say(player, "Nothing stands within 900 blocks.");
						return 0;
					}
					stand(player, (ServerLevel) player.level(), new BlockPos(next.middleX(), next.y() + next.spec().sizeY(), next.middleZ()));
					say(player, next.name() + " at " + next.middleX() + " " + next.y() + " " + next.middleZ());
					return 1;
				}))
				.then(Commands.literal("tunnel").executes(c -> {
					ServerPlayer player = c.getSource().getPlayerOrException();
					BlockPos at = Gates.firstTunnel();
					ServerLevel level = c.getSource().getServer().overworld();
					stand(player, level, Landing.surface(level, at.getX() + 6, at.getZ() + 6));
					return 1;
				}))
				.then(Commands.literal("home").executes(c -> {
					Trips.home(c.getSource().getPlayerOrException());
					return 1;
				}))
				.then(Commands.literal("hunt").executes(c -> {
					ServerPlayer player = c.getSource().getPlayerOrException();
					Copy copy = Copies.of(player.level());
					if (copy != null) {
						Notice.hunt(player, (ServerLevel) player.level(), copy, 1);
					}
					return 1;
				}))
				.then(Commands.literal("notice").then(Commands.argument("level", IntegerArgument.integer(0, 100)).executes(c -> {
					Notice.set(c.getSource().getPlayerOrException(), IntegerArgument.getInteger(c, "level"));
					return 1;
				})))
				.then(Commands.literal("list").executes(c -> {
					for (Copy copy : Copies.all()) {
						c.getSource().sendSystemMessage(Txt.of("&f" + copy.title() + " &7warp " + copy.warp() + "%, level " + copy.mobLevel() + (CopyWorlds.isOpen(copy) ? " &aloaded" : "")));
					}
					return Copies.all().size();
				})))
			.then(Commands.literal("piece").requires(Perms.admin())
				.then(Commands.literal("close").executes(c -> {
					ServerLevel level = PiecePreview.level();
					if (level != null) {
						for (ServerPlayer player : List.copyOf(level.players())) {
							Trips.home(player);
						}
					}
					PiecePreview.close();
					return 1;
				}))
				.then(Commands.argument("name", StringArgument.string())
					.suggests(SuggestionProviders.serverOnly((server, typing, builder) -> SuggestionContext.suggest(List.copyOf(PiecePreview.PIECES.keySet()), builder)))
					.executes(c -> {
						ServerPlayer player = c.getSource().getPlayerOrException();
						BlockPos at = PiecePreview.open(c.getSource().getServer(), StringArgument.getString(c, "name"));
						if (at == null) {
							c.getSource().sendFailure(Component.literal("No set piece goes by that name."));
							return 0;
						}
						stand(player, PiecePreview.level(), at);
						say(player, "A world of its own with only the piece in it, made as you walk. /cca piece close throws it away.");
						return 1;
					})))));
	}

	private static LiteralArgumentBuilder<CommandSourceStack> on(String verb, BiConsumer<ServerPlayer, Copy> action) {
		return Commands.literal(verb).then(Commands.argument("label", StringArgument.string())
			.suggests(SuggestionProviders.serverOnly((server, context, builder) -> SuggestionContext.suggest(Copies.all().stream().map(copy -> copy.label).toList(), builder)))
			.executes(c -> run(c, action)));
	}

	private static int run(CommandContext<CommandSourceStack> context, BiConsumer<ServerPlayer, Copy> action) throws CommandSyntaxException {
		Copy copy = Copies.byLabel(StringArgument.getString(context, "label"));
		if (copy == null) {
			context.getSource().sendFailure(Component.literal("There is no way into that one. /cca copy list shows the ones there are."));
			return 0;
		}
		action.accept(context.getSource().getPlayerOrException(), copy);
		return 1;
	}

	/** The copy after {@code here} in {@code all}, {@code second} from anywhere else, or null past the last. */
	static @Nullable Copy after(@Nullable Copy here, java.util.List<Copy> all, @Nullable Copy second) {
		if (here == null || !all.contains(here)) {
			return second;
		}
		int next = all.indexOf(here) + 1;
		return next < all.size() ? all.get(next) : null;
	}

	/** Whether a thing of this kind is worn, held or eaten, which is all a kit hands over. Ore, blocks and boss parts are plain material. */
	static boolean carried(ItemKind kind) {
		return kind != ItemKind.MATERIAL;
	}

	/** One of each, and 16 of what comes in a stack, which is the food. */
	static int kitCount(int stackSize) {
		return stackSize > 1 ? 16 : 1;
	}

	private static void kit(ServerPlayer player, Copy copy) {
		int given = 0;
		for (Kit.Entry entry : Kit.entries()) {
			CustomItem item = entry.copy() == copy ? CustomItems.find(entry.id()) : null;
			if (item != null && carried(item.kind())) {
				Gathering.give(player, CustomItems.stack(entry.id(), kitCount(item.stackSize())));
				given++;
			}
		}
		say(player, given == 0 ? "There is nothing in " + copy.title() + " to wear." : given + " things from " + copy.title() + ", at your feet if your pack is full.");
	}

	private static void stand(ServerPlayer player, ServerLevel level, BlockPos at) {
		level.getChunk(at.getX() >> 4, at.getZ() >> 4);
		player.teleportTo(level, at.getX() + 0.5, at.getY(), at.getZ() + 0.5, java.util.Set.of(), player.getYRot(), player.getXRot(), true);
		player.resetFallDistance();
	}

	private static String spot(@Nullable BlockPos at) {
		return at == null ? "none" : at.getX() + " " + at.getY() + " " + at.getZ();
	}

	private static void say(ServerPlayer player, String line) {
		Txt.send(player, "&7" + line);
	}
}
