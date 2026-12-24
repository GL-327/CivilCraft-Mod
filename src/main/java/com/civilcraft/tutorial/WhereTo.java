package com.civilcraft.tutorial;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Lore;
import com.civilcraft.core.gui.MainMenu;
import com.civilcraft.core.gui.MenuCompass;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Clickable;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.capitol.pass.CityPass;
import eu.pb4.sgui.api.ClickType;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.commands.suggestions.SuggestionProviders;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * What is where in the Capitol. The map table under the dome and {@code /where} open the list, and whatever somebody picks is shown to
 * them with the tutorial's arrow, which goes from corner to corner along the streets until they stand there.
 */
final class WhereTo extends PagedMenu<WhereTo.Place> {
	/** One place of the list. {@code id} is what somebody types after {@code /where}. */
	record Place(String id, String name, String item, String does, Anchor at) {
	}

	private static Place station(String id, String name, String item, String does, String type) {
		return new Place(id, name, "minecraft:" + item, does, Anchor.station(type));
	}

	private static Place door(String id, String name, String item, String does, String marker) {
		return new Place(id, name, "minecraft:" + item, does, Anchor.marker(marker));
	}

	static final List<Place> PLACES = List.of(
		door("trains", "The Monorail", "minecart", "The stairs up to both platforms. Four trains go round the city and stop at six places outside the hall.", "concourse.trains"),
		door("academy", "Academy", "writable_book", "New here? Every room has something to try, and /tutorial walks you through all of it.", "academy.door"),
		station("bank", "Bank", "gold_ingot", "Coins in the bank stay yours when you die.", "banker"),
		station("exchange", "The Exchange", "gold_nugget", "Buy and sell shares. The big board shows what they are worth.", "stock_broker"),
		station("auction", "Auction Room", "bell", "Sell to other players and bid on what they sell.", "auction_master"),
		station("bazaar", "Bazaar", "wheat", "Materials by the stack at the going price.", "bazaar_clerk"),
		station("depot", "Depot", "barrel", "Send goods away with a caravan and get paid when it arrives.", "caravan_factor"),
		station("fish", "Fish Hall", "cod", "The Fishmonger weighs and buys what you catch.", "fishmonger"),
		station("workshop", "Workshop", "crafting_table", "The big workbench with everything CivilCraft adds.", "workbench"),
		station("reforge", "Reforge Anvil", "anvil", "Give a weapon or a tool a new temper.", "capitol_reforge_anvil"),
		station("enchant", "Enchanters' Hall", "enchanting_table", "Pick the enchantment you want instead of rolling for one.", "enchanting_lectern"),
		station("altar", "Runic Altar", "amethyst_shard", "Runes and what they do to gear.", "runic_altar"),
		station("machines", "Machine Hall", "piston", "See what machines and minions do before you build your own.", "skill_minion"),
		station("library", "Library", "bookshelf", "Letters, records and everything MFLUX wrote down.", "librarian"),
		station("relics", "Relic Curator", "echo_shard", "Hand in relics and see what is still missing.", "relic_curator"),
		door("assembly", "The Assembly", "lectern", "Factions, elections and who runs what.", "faction_hall.door"),
		station("vote", "Election Podium", "paper", "Stand for mayor or vote for somebody who does.", "election_podium"),
		station("settle", "Settlement Cornerstone", "bricks", "Found a settlement or join one.", "settlement_cornerstone"),
		station("lodge", "Hunting Lodge", "bow", "The Huntmaster hands out bounties and pays for them.", "huntmaster"),
		station("slayer", "Slayer Altar", "wither_skeleton_skull", "Call something worse than what walks about at night.", "slayer_altar"),
		station("practice", "Practice Yard", "wooden_sword", "Dummies, a course to run and somebody who explains fighting.", "combat_instructor"),
		station("foreman", "Mining Foreman", "iron_pickaxe", "Mining contracts and the licence for deep ground.", "mining_foreman"),
		station("quests", "Quest Master", "book", "Work for today, for this week and for longer.", "quest_master"),
		station("notices", "Notice Board", "oak_sign", "What is going on this week.", "notice_board"),
		station("lab", "Containment Lab", "iron_bars", "What was caught and is kept behind glass.", "containment_spawner"),
		door("doorway", "Doorway Hall", "ender_eye", "The one doorway MFLUX left standing. It leads into a copy.", "doorway_hall.door"),
		door("observatory", "Observatory", "spyglass", "A look at the sky and at what is not in it any more.", "observatory.door"),
		door("post", "Post Office", "paper", "Letters and parcels.", "post_office.door"),
		door("inn", "Inn", "red_bed", "A fire, a table and a bed.", "inn.door"),
		door("quay", "The Quay", "oak_boat", "The lake, and a good place to fish.", "quay.door"),
		station("monument", "Monument", "nether_star", "Who did what first.", "capitol_monument"),
		station("waystone", "Waystone", "lodestone", "Travel from here to every waystone you have found.", "field_waystone"),
		station("shop_mining", "Mining Shop", "raw_iron", "Buys and sells what comes out of the ground.", "shop_mining"),
		station("shop_farming", "Farming Shop", "carrot", "Buys and sells crops and seeds.", "shop_farming"),
		station("shop_foraging", "Foraging Shop", "oak_log", "Buys and sells wood and saplings.", "shop_foraging"),
		station("shop_fishing", "Fishing Shop", "fishing_rod", "Buys and sells what comes out of the water.", "shop_fishing"),
		station("shop_mobs", "Mob Drops Shop", "bone", "Buys and sells what creatures leave behind.", "shop_mob_drops"),
		station("shop_brewing", "Brewing Shop", "brewing_stand", "Buys and sells what goes into a potion.", "shop_brewing"),
		station("shop_building", "Building Shop", "stone_bricks", "Buys and sells blocks to build with.", "shop_building"),
		station("shop_food", "Food Shop", "bread", "Buys and sells something to eat.", "shop_food"),
		station("shop_tools", "Tool Shop", "iron_axe", "Tools to begin with.", "shop_tools"),
		station("shop_stations", "Station Shop", "smithing_table", "Stations for your own base.", "shop_stations"));

	/** Ticks between two looks at everybody who is shown the way. */
	private static final int PERIOD = 5;
	/** This close to the place somebody is there. */
	private static final double THERE = 3.5;
	/** The arrow goes away by itself after this long. */
	private static final long LONGEST = 20 * 60 * 5;
	/** The column of the top bar that opens the City Pass. */
	private static final int PASS = 4;
	/**
	 * How wide and how high the part of the map table is that can be clicked. The table is seven blocks across, and it goes over the eyes of
	 * whoever stands at it, so that neither the plants on its edge nor the houses on it are in the way.
	 */
	private static final float TABLE = 7.2f, TABLE_HIGH = 2.2f;

	private static final Map<UUID, Lead> LEADS = new HashMap<>();
	private static @Nullable Scene table;
	private static @Nullable BlockPos tableAt;

	/** Somebody who is shown the way. */
	private static final class Lead {
		final ServerPlayer player;
		final Place place;
		final Pointer pointer = new Pointer();
		final long until = Tasks.tick() + LONGEST;

		Lead(ServerPlayer player, Place place) {
			this.player = player;
			this.place = place;
		}
	}

	private WhereTo(ServerPlayer player) {
		super(player, "&8Where to?");
	}

	static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("where")
			.executes(ctx -> {
				show(ctx.getSource().getPlayerOrException());
				return 1;
			})
			.then(Commands.argument("place", StringArgument.greedyString())
				.suggests(SuggestionProviders.serverOnly((server, ctx, builder) -> SuggestionContext.suggest(PLACES.stream().map(Place::id), builder)))
				.executes(ctx -> {
					ServerPlayer player = ctx.getSource().getPlayerOrException();
					String word = StringArgument.getString(ctx, "place");
					Place place = find(word);
					if (word.equalsIgnoreCase("stop")) {
						stop(player.getUUID());
					} else if (place == null) {
						show(player);
					} else {
						lead(player, place);
					}
					return 1;
				}))));
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			Tasks.every(PERIOD, WhereTo::tick);
			Tasks.every(40, WhereTo::standTable);
		});
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
			LEADS.values().forEach(lead -> lead.pointer.clear());
			LEADS.clear();
			table = null;
			tableAt = null;
		});
	}

	/** The place somebody means by a word: its id, its name or the start of either. */
	static @Nullable Place find(String word) {
		String said = word.strip().toLowerCase(Locale.ROOT);
		Place close = null;
		for (Place place : PLACES) {
			String name = place.name().toLowerCase(Locale.ROOT);
			if (place.id().equals(said) || name.equals(said)) {
				return place;
			}
			if (close == null && said.length() > 2 && (place.id().startsWith(said) || name.contains(said))) {
				close = place;
			}
		}
		return close;
	}

	static void show(ServerPlayer player) {
		if (away(player)) {
			Txt.actionBar(player, "&cThis works in the Capitol. &7/spawn takes you there.");
		} else {
			new WhereTo(player).open();
			Tutorial.signal(player, "where");
		}
	}

	private static boolean away(ServerPlayer player) {
		return !Capitol.isDesigned() || !Capitol.contains(player.level(), player.blockPosition());
	}

	/** Whether this player is being shown the way to something from the list, so that the tutorial keeps its own arrow back. */
	static boolean leads(ServerPlayer player) {
		return LEADS.containsKey(player.getUUID());
	}

	static void lead(ServerPlayer player, Place place) {
		stop(player.getUUID());
		if (away(player)) {
			show(player);
			return;
		}
		LEADS.put(player.getUUID(), new Lead(player, place));
		Txt.send(player, "&7Follow the arrow to &b" + place.name() + "&7. &f/where stop &7takes it away.");
	}

	static void stop(UUID player) {
		Lead lead = LEADS.remove(player);
		if (lead != null) {
			lead.pointer.clear();
		}
	}

	private static void tick() {
		for (Lead lead : List.copyOf(LEADS.values())) {
			ServerPlayer player = lead.player;
			Anchor.Pos to = lead.place.at().find(Tutorial.PLACES);
			if (to == null || player.isRemoved() || player.hasDisconnected() || away(player) || Tasks.tick() > lead.until) {
				stop(player.getUUID());
				continue;
			}
			Anchor.Pos me = Tutorial.pos(player.position());
			if (to.near(me, THERE)) {
				stop(player.getUUID());
				Txt.actionBar(player, "&aHere it is: &f" + lead.place.name());
				continue;
			}
			Anchor.Pos next = Scenes.lead(player, to);
			lead.pointer.update(player, next, Viewers.bedrock(player));
			double walk = Capitol.streets().distance(player.position(), new Vec3(to.x(), to.y(), to.z()));
			double left = Math.max(walk, me.flatDistance(to));
			double rise = to.y() - player.getY();
			Txt.actionBar(player, "&b" + lead.place.name() + "&7: &f" + Math.round(left) + " blocks, " + Heading.side(next.x() - me.x(), next.z() - me.z(), player.getYRot())
				+ (me.flatDistance(to) < 14 && Math.abs(rise) > 4 ? rise > 0 ? " and higher up" : " and further down" : ""));
		}
	}

	/** Makes the map table something to click. It moves when the Capitol is built again and is put back when its chunk comes back. */
	private static void standTable() {
		Capitol.Marker mark = Capitol.marker(Steps.START);
		// The mark is in front of the table, three to the south of its middle and level with its top.
		BlockPos at = mark == null ? null : mark.pos().offset(0, -1, -3);
		if (table != null && (at == null || !at.equals(tableAt) || table.isEnded() || table.isSkipped())) {
			table.stop();
			table = null;
		}
		if (table == null && at != null && Tasks.server().overworld().isLoaded(at)) {
			table = Scene.at(Tasks.server().overworld(), Vec3.atBottomCenterOf(at));
			Clickable.attach(table, TABLE, TABLE_HIGH, WhereTo::clicked);
			table.start();
			tableAt = at;
		}
	}

	/**
	 * A use with the compass in hand means the menu, and the walk asks for just that beside the table. Only while the walk points at the
	 * table does the table come first.
	 */
	private static void clicked(ServerPlayer player, boolean attack) {
		TutorialData data = Tutorial.data(player);
		if (!attack && MenuCompass.is(player.getMainHandItem()) && !(Flow.running(data) && Flow.current(data).id().equals("map"))) {
			MainMenu.open(player);
		} else {
			show(player);
		}
	}

	@Override
	protected void draw() {
		super.draw();
		int stamps = CityPass.count(player);
		set(PASS, Icon.of(Items.MAP).name("&6City Pass").lore(List.of("&7Every building stamps it once.", "&7You have &f" + stamps + " &7of &f" + CityPass.stamps().size() + "&7.", "",
			"&eClick to open it")), click -> CityPass.open(player));
	}

	@Override
	protected List<Place> entries() {
		List<Place> out = new ArrayList<>();
		for (Place place : PLACES) {
			if (place.at().find(Tutorial.PLACES) != null) {
				out.add(place);
			}
		}
		return out;
	}

	@Override
	protected boolean searchable() {
		return true;
	}

	@Override
	protected String searchText(Place place) {
		return place.name() + " " + place.does();
	}

	@Override
	protected Icon icon(Place place) {
		List<String> lore = new ArrayList<>(Lore.wrap("&7", place.does()));
		lore.add("");
		lore.add("&e" + Words.fill("{Click} to be shown the way", Viewers.bedrock(player)));
		ItemStack stack = TutorialAuction.stack(place.item());
		return (stack == null ? Icon.of(Items.COMPASS) : Icon.plain(stack)).name("&b" + place.name()).lore(lore);
	}

	@Override
	protected void clicked(Place place, ClickType click) {
		close();
		lead(player, place);
	}
}
