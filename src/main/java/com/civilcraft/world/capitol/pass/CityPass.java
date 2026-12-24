package com.civilcraft.world.capitol.pass;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.station.StationItems;
import com.civilcraft.world.capitol.Capitol;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.Commands;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.Level;
import org.jspecify.annotations.Nullable;

/**
 * The card of everybody who visits the Capitol. Whoever walks into a building for the first time gets its stamp and a few coins. Most
 * houses make one thing for the people who work there, and a stamp lets a visitor buy it. All stamps together are worth the Key to the City.
 */
public final class CityPass {
	/** A building with a stamp. {@code piece} is its spec without the {@code capitol_} and {@code goods} the item it sells, or null. */
	record House(String piece, String name, String marker, String icon, String says, @Nullable String goods, long price) {
		/** What it sells, or null while there is no such item. */
		@Nullable CustomItem sells() {
			return goods == null ? null : CustomItems.find(goods);
		}
	}

	/** What a player's card holds. */
	public static final class Data {
		public List<String> stamps = new ArrayList<>();
		public boolean key;
	}

	static final String KEY = "key_to_the_city";
	/** The places without a roof. Anywhere else a stamp needs one overhead, since the ground of a round house has streets in its corners. */
	static final Set<String> OPEN = Set.of("practice_yard", "fountain", "quay", "town_houses", "south_gate");
	private static final long COINS = 100;
	private static final ProfileKey<Data> DATA = ProfileKey.of("city_pass", Data.class, Data::new);

	static final List<House> HOUSES = List.of(
		house("concourse", "The Concourse", "concourse.trains", "minecart", "The hall where everybody arrives and all the trains meet.", "handcar_whistle", 24_000),
		house("academy", "The Academy", "academy.door", "writable_book", "Two rooms in a book and everything a beginner needs.", null, 0),
		house("library", "The Library", "library.door", "bookshelf", "Everything MFLUX wrote down and a few things it did not.", "overdue_book", 18_000),
		house("faction_hall", "The Assembly", "faction_hall.door", "lectern", "Eight alcoves, one council table and a stone older than the maps.", null, 0),
		house("observatory", "The Observatory", "observatory.door", "spyglass", "The stars are the right ones. They are nearly sure.", "pocket_sky", 45_000),
		house("auction_room", "The Auction Room", "auction_room.door", "bell", "Hold it up and it is yours.", "going_going_gone", 60_000),
		house("exchange", "The Exchange", "exchange.door", "gold_nugget", "The tape has never stopped.", "closing_bell", 16_000),
		house("bank", "The Bank", "bank.door", "gold_ingot", "The vault door will not close again.", "small_change", 22_000),
		house("post_office", "The Post Office", "post_office.door", "paper", "Letters for people who have not been copied yet.", "last_post", 12_000),
		house("fountain", "The World Fountain", "fountain.edge", "heart_of_the_sea", "Four contractors hold up the world and one of them is tired.", null, 0),
		house("workshop", "The Workshop", "workshop.door", "crafting_table", "Mind the hammer.", null, 0),
		house("machine_hall", "The Machine Hall", "machine_hall.door", "piston", "The whole house is one engine.", "spare_minute", 20_000),
		house("enchanters_hall", "The Enchanters' Hall", "enchanters_hall.door", "enchanting_table", "There is a room inside the crystal.", null, 0),
		house("depot", "The Depot", "depot.door", "barrel", "A wagon big enough to work in.", null, 0),
		house("relay", "The Relay Mast", "relay.door", "lightning_rod", "One desk for every copy. Step into the lift.", "party_line", 8_000),
		house("practice_yard", "The Practice Yard", "practice_yard.door", "wooden_sword", "Fight here before you fight outside.", "second_wind", 30_000),
		house("hunt_lodge", "The Hunt Lodge", "hunt_lodge.door", "bow", "Old Marrow carried the first hunters here. She still keeps the rain off.", "old_marrows_bell", 50_000),
		house("containment_lab", "The Containment Lab", "containment_lab.door", "iron_bars", "Cell two lets itself out and is back for dinner.", "visitors_pass", 28_000),
		house("doorway_hall", "The Doorway Hall", "doorway_hall.door", "ender_eye", "The one doorway MFLUX left standing.", "door_chalk", 80_000),
		house("fish_hall", "The Fish Hall", "fish_hall.door", "cod", "Walk right in and mind the tongue.", "the_one_that_got_away", 26_000),
		house("inn", "The Lake Inn", "inn.door", "red_bed", "No straight corners inside.", "warming_pan", 14_000),
		house("quay", "The Quay", "quay.door", "oak_boat", "Nine places to fish and no hurry.", null, 0),
		house("town_houses", "Well Court", "town_houses.door_1", "oak_door", "Four houses, all open.", null, 0),
		house("south_gate", "The South Gate", "south_gate.door", "copper_block", "Beyond this you look after yourself.", null, 0));

	private CityPass() {
	}

	private static House house(String piece, String name, String marker, String icon, String says, @Nullable String goods, long price) {
		return new House(piece, name, marker, "minecraft:" + icon, says, goods, price);
	}

	/** The buildings that have a stamp, each with the mark somebody is led to. */
	public static List<String[]> stamps() {
		return HOUSES.stream().map(house -> new String[] {house.piece(), house.marker()}).toList();
	}

	/** How many stamps a player has. */
	public static int count(ServerPlayer player) {
		return of(player).stamps.size();
	}

	public static void open(ServerPlayer player) {
		new CityPassMenu(player).open();
	}

	public static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("citypass").executes(ctx -> {
			open(ctx.getSource().getPlayerOrException());
			return 1;
		})));
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(20, () -> {
			if (Capitol.isDesigned()) {
				server.getPlayerList().getPlayers().forEach(CityPass::look);
			}
		}));
	}

	static Data of(ServerPlayer player) {
		return Profiles.of(player).get(DATA);
	}

	/** Stamps the card of somebody who stands in a building they have not been in. Riding past on a train does not count. */
	private static void look(ServerPlayer player) {
		if (player.isSpectator() || player.isPassenger() || player.level().dimension() != Level.OVERWORLD) {
			return;
		}
		String in = Capitol.building(player.blockPosition());
		House house = in == null ? null : HOUSES.stream().filter(each -> each.piece().equals(in)).findFirst().orElse(null);
		if (house == null || of(player).stamps.contains(in) || !OPEN.contains(in) && player.level().canSeeSky(player.blockPosition().above())) {
			return;
		}
		Data data = of(player);
		data.stamps.add(in);
		Profiles.of(player).markDirty();
		Coins.give(player.getUUID(), COINS, Reason.CITY_STAMP, house.name());
		CustomItem goods = house.sells();
		Txt.send(player, "&aStamp " + data.stamps.size() + " of " + HOUSES.size() + ": &f" + house.name() + "&7. &6+" + COINS + " coins"
			+ (goods == null ? "" : "&7. It sells " + "&b" + goods.name()) + "&7. &f/citypass &7shows your card.");
		player.level().playSound(null, player.blockPosition(), SoundEvents.VILLAGER_WORK_CARTOGRAPHER, SoundSource.PLAYERS, 0.8f, 1.1f);
		if (full(data)) {
			Txt.title(player, "&6&lCitizen of honour", "&7Collect your key with &f/citypass", 10, 70, 20);
		}
	}

	static boolean full(Data data) {
		return HOUSES.stream().allMatch(house -> data.stamps.contains(house.piece()));
	}

	/** Hands over the key, once. */
	static void collect(ServerPlayer player) {
		Data data = of(player);
		if (full(data) && !data.key && CustomItems.find(KEY) != null) {
			data.key = true;
			Profiles.of(player).markDirty();
			StationItems.give(player, CustomItems.stack(KEY, 1));
			Txt.send(player, "&6The Key to the City is yours. &7Turn it in the air and a way back here opens.");
			player.level().playSound(null, player.blockPosition(), SoundEvents.UI_TOAST_CHALLENGE_COMPLETE, SoundSource.PLAYERS, 0.8f, 1);
		}
	}

	static void buy(ServerPlayer player, House house) {
		CustomItem goods = house.sells();
		if (goods == null || !of(player).stamps.contains(house.piece())) {
			return;
		}
		if (!Coins.take(player.getUUID(), house.price(), Reason.SHOP_PURCHASE, goods.name())) {
			Txt.send(player, "&cYou need " + Txt.num(house.price() - Coins.purse(player.getUUID())) + " more coins for that.");
			return;
		}
		StationItems.give(player, CustomItems.stack(goods.id(), 1));
		Txt.send(player, "&7" + house.name() + " sold you " + "&b" + goods.name() + "&7 for &6" + Txt.num(house.price()) + " coins&7.");
		player.level().playSound(null, player.blockPosition(), SoundEvents.VILLAGER_YES, SoundSource.PLAYERS, 0.8f, 1);
	}
}
