package com.civilcraft.fishing;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Layout;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.items.CustomItems;
import com.civilcraft.orders.Orders;
import com.civilcraft.skills.Skill;
import com.civilcraft.skills.Skills;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.station.Dressing;
import com.civilcraft.world.station.StationType;
import com.civilcraft.world.station.StationTypes;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.npc.villager.VillagerProfession;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/** The fishmonger at the Capitol: buys the fish you catch by length and mass, and posts three orders a day. */
public final class Fishmonger {
	public static final String STATION = "fishmonger";

	private Fishmonger() {
	}

	public static void init() {
		StationTypes.register(StationType.of("fishmonger", "&bFishmonger")
			.npc(VillagerProfession.FISHERMAN)
			.prompt("Sell Fish")
			.dress((host, station) -> Dressing.label(host, 2.5, List.of(Txt.of("&b&lFishmonger"), Txt.of("&8Site Kitchens"))))
			.onUse((player, station) -> new Counter(player).open()));
	}

	private static AnglerBook today(ServerPlayer player) {
		AnglerBook book = Catches.book(player);
		long day = Orders.today();
		book.rollDay(day);
		if (book.orderDay != day) {
			book.orderDay = day;
			book.orders = new ArrayList<>(FishOrders.generate(player.getUUID().getLeastSignificantBits() * 31 + day, Skills.level(player, Skill.FISHING)));
			Profiles.of(player).markDirty();
		}
		return book;
	}

	/** A stack the kitchens price: one of the species with an item of their own, with a size on it. */
	private static Sizing.Size priced(ItemStack stack) {
		return FishStack.sizeOf(stack);
	}

	/** Sells fish from the pack (or only the hand) until the day's limit is reached. Returns the coins paid. */
	static long sell(ServerPlayer player, boolean handOnly) {
		AnglerBook book = today(player);
		int level = Skills.level(player, Skill.FISHING);
		long room = FishMarket.salesLimit(level) - book.paidToday;
		long total = 0;
		int fishSold = 0;
		var inventory = player.getInventory();
		for (int slot = 0; slot < inventory.getContainerSize(); slot++) {
			ItemStack stack = inventory.getItem(slot);
			if (handOnly && stack != player.getMainHandItem()) {
				continue;
			}
			Sizing.Size size = priced(stack);
			Fish fish = FishStack.speciesOf(stack);
			if (size == null || fish == null) {
				continue;
			}
			int sold = 0;
			while (sold < stack.getCount()) {
				long price = FishMarket.price(fish, size, book.soldToday.getOrDefault(fish.id, 0));
				if (price > room - total) {
					break;
				}
				total += price;
				sold++;
				book.soldToday.merge(fish.id, 1, Integer::sum);
			}
			stack.shrink(sold);
			fishSold += sold;
		}
		if (total > 0) {
			book.paidToday += total;
			Profiles.of(player).markDirty();
			Coins.give(player.getUUID(), total, Reason.FISHING, "Fish sold");
			Txt.send(player, "&bThe kitchens took &f" + fishSold + (fishSold == 1 ? " fish" : " fish") + " &7and paid &6" + Txt.num(total) + " &7coins.");
			Sfx.playTo(player, SoundEvents.EXPERIENCE_ORB_PICKUP, 0.7f, 1.1f);
		} else if (room <= 0) {
			Txt.send(player, "&7The kitchens have paid out all they will to you today. Come back tomorrow.");
		} else {
			Txt.send(player, "&7There is nothing here the kitchens will price.");
		}
		return total;
	}

	/** Hands in the fish for an order if the pack holds enough long ones. Returns why not, or null. */
	static String deliver(ServerPlayer player, int index) {
		AnglerBook book = today(player);
		if (index < 0 || index >= book.orders.size()) {
			return "That order is not there.";
		}
		FishOrders.Order order = book.orders.get(index);
		if (order.done) {
			return "That order is filled already.";
		}
		int level = Skills.level(player, Skill.FISHING);
		long room = FishMarket.dailyLimit(level) - book.paidToday;
		if (room <= 0) {
			return "The kitchens have paid out all they will to you today.";
		}
		var inventory = player.getInventory();
		List<Integer> slots = new ArrayList<>();
		int found = 0;
		for (int slot = 0; slot < inventory.getContainerSize() && found < order.count; slot++) {
			ItemStack stack = inventory.getItem(slot);
			Sizing.Size size = priced(stack);
			Fish fish = FishStack.speciesOf(stack);
			if (size != null && fish != null && fish.id.equals(order.fish) && size.cm() >= order.minCm) {
				slots.add(slot);
				found += stack.getCount();
			}
		}
		if (found < order.count) {
			return "You need " + order.count + " " + FishCatalog.byId(order.fish).name + " of " + order.minCm + " cm or more.";
		}
		int left = order.count;
		for (int slot : slots) {
			ItemStack stack = inventory.getItem(slot);
			int take = Math.min(left, stack.getCount());
			stack.shrink(take);
			left -= take;
		}
		long pay = Math.min(order.coins, room);
		order.done = true;
		book.paidToday += pay;
		book.paidForOrders += pay;
		Profiles.of(player).markDirty();
		Coins.give(player.getUUID(), pay, Reason.FISHING, "Kitchen order");
		Txt.send(player, "&bOrder filled. &7The kitchens paid &6" + Txt.num(pay) + " &7coins.");
		Sfx.playTo(player, SoundEvents.PLAYER_LEVELUP, 0.6f, 1.4f);
		return null;
	}

	private static final class Counter extends Menu {
		Counter(ServerPlayer player) {
			super(player, "&8Fishmonger", 4);
		}

		@Override
		protected void draw() {
			AnglerBook book = today(player);
			int level = Skills.level(player, Skill.FISHING);
			long limit = FishMarket.dailyLimit(level);
			set(4, Icon.of(Items.PAPER).name("&bSite Kitchens").lore("&7Fish are priced by length and mass.", "&7Each fish of one kind sold in a day pays a little less.",
				"", "&7Paid today: &6" + Txt.num(book.paidToday) + " &7of &6" + Txt.num(limit), "&8The limit grows with your Fishing level."));
			set(10, Icon.of(Items.COD_BUCKET).name("&aSell every fish in your pack").lore("&7Only fish with a length and mass on them.", "&8Stops at the day's limit."), () -> {
				sell(player, false);
				refresh();
			});
			set(12, Icon.of(Items.COD).name("&aSell the fish in your hand"), () -> {
				sell(player, true);
				refresh();
			});
			int[] slots = Layout.row(2, FishOrders.PER_DAY);
			for (int i = 0; i < book.orders.size() && i < slots.length; i++) {
				int index = i;
				FishOrders.Order order = book.orders.get(i);
				Fish fish = FishCatalog.byId(order.fish);
				Icon icon = fish != null && fish.custom() ? Icon.of(CustomItems.resolve(fish.id, 1)) : Icon.of(Items.PAPER);
				set(slots[i], icon.name((order.done ? "&a" : "&e") + "Order: " + order.count + " " + (fish == null ? order.fish : fish.name))
					.lore("&7Each " + order.minCm + " cm or longer", "&7Pays: &6" + Txt.num(order.coins), "", order.done ? "&aFilled" : "&eClick to hand in"), () -> {
					String why = deliver(player, index);
					if (why != null) {
						Txt.actionBar(player, "&c" + why);
					}
					refresh();
				});
			}
		}
	}
}
