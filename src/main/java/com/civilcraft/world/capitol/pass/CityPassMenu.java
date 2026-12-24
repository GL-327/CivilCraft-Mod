package com.civilcraft.world.capitol.pass;

import com.civilcraft.core.gui.Confirm;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Lore;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.text.Txt;
import com.civilcraft.economy.Coins;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.CustomItems;
import com.civilcraft.tutorial.Tutorial;
import eu.pb4.sgui.api.ClickType;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/** The City Pass laid open: every building with its stamp and what it sells to those who have it. */
final class CityPassMenu extends PagedMenu<CityPass.House> {
	/** The free column of the top bar in the middle, for the key. */
	private static final int KEY = 4;

	CityPassMenu(ServerPlayer player) {
		super(player, "&8City Pass");
	}

	@Override
	protected List<CityPass.House> entries() {
		return CityPass.HOUSES;
	}

	@Override
	protected void draw() {
		super.draw();
		CityPass.Data data = CityPass.of(player);
		int have = (int) CityPass.HOUSES.stream().filter(house -> data.stamps.contains(house.piece())).count();
		CustomItem key = CustomItems.find(CityPass.KEY);
		Icon icon = (key == null || !CityPass.full(data) ? Icon.of(Items.TRIPWIRE_HOOK) : Icon.of(CustomItems.stack(CityPass.KEY, 1))).name("&6Key to the City");
		List<String> lore = new ArrayList<>(Lore.wrap("&7", "It opens a door to the Capitol from anywhere. It is for people who have been in every house."));
		lore.add("");
		lore.add("&7Stamps &f" + have + " &7of &f" + CityPass.HOUSES.size());
		if (data.key) {
			lore.add("&aYou have it.");
		} else if (CityPass.full(data)) {
			lore.add("&eClick to collect");
		}
		set(KEY, icon.lore(lore), click -> {
			CityPass.collect(player);
			refresh();
		});
	}

	@Override
	protected Icon icon(CityPass.House house) {
		boolean stamped = CityPass.of(player).stamps.contains(house.piece());
		CustomItem goods = house.sells();
		List<String> lore = new ArrayList<>(Lore.wrap("&7", house.says()));
		lore.add("");
		if (!stamped) {
			lore.add("&8No stamp yet." + (goods == null ? "" : " It sells something."));
			lore.add("&eClick to be shown the way");
			return Icon.of(Items.DYE.gray()).name("&7" + house.name()).lore(lore);
		}
		lore.add("&aStamped");
		if (goods != null) {
			boolean enough = Coins.purse(player.getUUID()) >= house.price();
			lore.add("&7Sells &b" + goods.name() + " &7for &6" + Txt.num(house.price()) + " coins");
			lore.add(enough ? "&eClick to look at it and buy it" : "&cYou have " + Txt.num(Coins.purse(player.getUUID())) + " coins");
			return Icon.of(CustomItems.stack(goods.id(), 1)).name("&f" + house.name()).lore(lore);
		}
		return Icon.plain(CustomItems.resolve(house.icon(), 1)).name("&f" + house.name()).lore(lore);
	}

	@Override
	protected void clicked(CityPass.House house, ClickType click) {
		if (!CityPass.of(player).stamps.contains(house.piece())) {
			close();
			Tutorial.lead(player, house.name(), house.marker());
			return;
		}
		CustomItem goods = house.sells();
		if (goods != null) {
			// The stack itself is the summary, so everything it does can be read before the coins are gone.
			Confirm.ask(player, "&8Buy for " + Txt.num(house.price()) + " coins?", Icon.of(CustomItems.stack(goods.id(), 1)), () -> {
				CityPass.buy(player, house);
				new CityPassMenu(player).open();
			});
		}
	}
}
