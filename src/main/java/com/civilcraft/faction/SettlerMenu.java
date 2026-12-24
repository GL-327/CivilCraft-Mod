package com.civilcraft.faction;

import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Layout;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.economy.Reason;
import com.civilcraft.economy.shop.Selling;
import com.civilcraft.economy.shop.Shop;
import com.civilcraft.economy.shop.ShopCatalog;
import com.civilcraft.economy.shop.StoreList;
import com.civilcraft.items.CustomItems;
import com.civilcraft.settlement.Citizen;
import com.civilcraft.settlement.Settlement;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * A settler of a faction's settlement. Members sell to the settler at more than the store pays and buy at less than the store
 * charges, and the margin grows with the settlement's tier. A settler pays out only so much to one player in a day.
 */
public final class SettlerMenu extends Menu {
	private static final int STOCK = 15;

	static final class Day {
		long day;
		long paid;
	}

	static final class Data {
		Map<UUID, Day> days = new HashMap<>();
	}

	private static final JsonStore<Data> STORE = JsonStore.open("settler_pay.json", Data.class, Data::new);

	private final Settlement settlement;
	private final Citizen settler;

	private SettlerMenu(ServerPlayer player, Settlement settlement, Citizen settler) {
		super(player, "&8" + settler.name + " the " + settler.job.label, 5);
		this.settlement = settlement;
		this.settler = settler;
	}

	public static void open(ServerPlayer player, Settlement settlement, Citizen settler) {
		new SettlerMenu(player, settlement, settler).open();
	}

	/** What a settler has paid this player today. */
	static long paidToday(UUID player) {
		Day day = STORE.get().days.get(player);
		return day == null || day.day != LocalDate.now().toEpochDay() ? 0 : day.paid;
	}

	private static void addPaid(UUID player, long coins) {
		Day day = STORE.get().days.computeIfAbsent(player, id -> new Day());
		long today = LocalDate.now().toEpochDay();
		if (day.day != today) {
			day.day = today;
			day.paid = 0;
		}
		day.paid += coins;
		STORE.markDirty();
	}

	@Override
	protected void draw() {
		int tier = settlement.tier;
		long left = SettlerRules.payable(Long.MAX_VALUE / 4, tier, paidToday(player.getUUID()));
		set(4, Icon.of(Items.EMERALD).name("&e" + settler.name + " the " + settler.job.label).lore(
			"&7Pays &a" + SettlerRules.PAY_PER_TIER * tier + "% &7over the store and charges &a" + SettlerRules.DISCOUNT_PER_TIER * tier + "% &7under it.",
			"&7The better the tier, the better the rate.",
			"&7Will pay you &6" + Txt.num(left) + " &7more coins today.",
			settlement.producing() ? "&7The settlers are at work." : "&cThe settlers are not working until upkeep is paid."));
		ItemStack held = player.getMainHandItem();
		String id = Selling.sellableId(held);
		long unit = id == null ? 0 : SettlerRules.pays(Shop.sellPrice(id), tier);
		if (id == null) {
			set(Layout.row(1, 2)[0], Icon.of(Items.HOPPER).name("&7Sell what you hold").lore("&7Hold a plain item the stores buy."));
		} else {
			set(Layout.row(1, 2)[0], Icon.of(held.getItem()).name("&aSell the stack you hold").lore("&7" + unit + " coins each, the store pays " + Shop.sellPrice(id),
				"", "&eLeft click: this stack", "&eRight click: all of this kind in your pack"), click -> sellHeld(id, unit, click.isRight));
		}
		set(Layout.row(1, 2)[1], Icon.of(Items.BARREL).name("&eToday's stock").lore("&7What the settlers have to sell is below.", "&7It changes each day."));
		List<String> stock = stock(settlement, LocalDate.now().toEpochDay());
		int[] slots = Layout.grid(2, stock.size());
		for (int i = 0; i < stock.size(); i++) {
			String good = stock.get(i);
			long price = price(good, tier);
			String why = StoreList.lock(player, good);
			Icon icon = Icon.of(CustomItems.resolve(good, 1)).lore("&7" + Txt.num(price) + " coins each, the store asks " + Txt.num(StoreList.buyPrice(good)));
			if (why != null) {
				set(slots[i], icon.lore("&cLocked: " + why));
			} else {
				set(slots[i], icon.lore("", "&eLeft click: buy 1", "&eRight click: buy 16"), click -> buy(good, price, click.isRight ? 16 : 1));
			}
		}
	}

	/** What a settler of this tier asks for an item of the store's list. */
	static long price(String id, int tier) {
		return SettlerRules.charges(StoreList.buyPrice(id), tier, SettlerRules.pays(Shop.sellPrice(id), tier));
	}

	/** The goods the settlers of a settlement have today: the same for everybody, different from day to day. */
	static List<String> stock(Settlement settlement, long day) {
		List<String> shelf = new ArrayList<>();
		for (ShopCatalog.Entry entry : StoreList.entries(null)) {
			if (entry.sold() && StoreList.buyPrice(entry.id()) > 0) {
				shelf.add(entry.id());
			}
		}
		Random random = new Random(settlement.id.hashCode() * 31L + day);
		List<String> chosen = new ArrayList<>();
		while (chosen.size() < Math.min(STOCK, shelf.size())) {
			String id = shelf.get(random.nextInt(shelf.size()));
			if (!chosen.contains(id)) {
				chosen.add(id);
			}
		}
		return chosen;
	}

	private void sellHeld(String id, long unit, boolean all) {
		if (!settlement.producing()) {
			Txt.send(player, "&cThe settlers are not working until upkeep is paid.");
			return;
		}
		Inventory pack = player.getInventory();
		ItemStack held = player.getMainHandItem();
		int wanted = 0;
		for (int slot = 0; slot < Inventory.INVENTORY_SIZE; slot++) {
			ItemStack stack = pack.getItem(slot);
			wanted += offered(stack, held, id, all) ? stack.getCount() : 0;
		}
		long payable = SettlerRules.payable(Long.MAX_VALUE / 4, settlement.tier, paidToday(player.getUUID()));
		int count = SettlerRules.affordable(unit, wanted, payable);
		if (count <= 0) {
			Txt.send(player, "&cThe settlers will pay you no more today.");
			return;
		}
		long gross = unit * count;
		if (Coins.purse(player.getUUID()) > Coins.MAX_BALANCE - gross) {
			Txt.send(player, "&cYour purse cannot hold that.");
			return;
		}
		int left = count;
		for (int slot = 0; slot < Inventory.INVENTORY_SIZE && left > 0; slot++) {
			ItemStack stack = pack.getItem(slot);
			if (offered(stack, held, id, all)) {
				int take = Math.min(left, stack.getCount());
				stack.shrink(take);
				left -= take;
			}
		}
		Coins.give(player.getUUID(), gross, Reason.SHOP_SALE, "Sold to a settler of " + settlement.name);
		addPaid(player.getUUID(), gross);
		Txt.send(player, "&aSold &f" + count + " &afor &6" + Txt.num(gross) + " &acoins.");
		refresh();
	}

	private static boolean offered(ItemStack stack, ItemStack held, String id, boolean all) {
		return (all || stack == held) && id.equals(Selling.sellableId(stack));
	}

	private void buy(String id, long price, int count) {
		if (!settlement.producing()) {
			Txt.send(player, "&cThe settlers are not working until upkeep is paid.");
			return;
		}
		ItemStack proto = CustomItems.resolve(id, 1);
		int n = Math.min(count, proto.getMaxStackSize());
		if (!Coins.take(player.getUUID(), price * n, Reason.SHOP_PURCHASE, "Bought from a settler of " + settlement.name)) {
			Txt.send(player, "&cYou need &6" + Txt.num(price * n) + " &ccoins in your purse.");
			return;
		}
		ItemStack stack = proto.copyWithCount(n);
		if (!player.getInventory().add(stack)) {
			player.drop(stack, false, net.minecraft.util.Prediction.PREDICTED);
		}
		refresh();
	}
}
