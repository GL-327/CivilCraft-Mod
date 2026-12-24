package com.civilcraft.tutorial;

import com.civilcraft.core.gui.Confirm;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.tutorial.PrizeRoll.Lot;
import com.civilcraft.tutorial.PrizeRoll.Prize;
import com.civilcraft.vfx.Viewers;
import eu.pb4.sgui.api.ClickType;
import java.util.List;
import java.util.Random;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Prediction;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.jspecify.annotations.Nullable;

/**
 * An auction house that looks and works like the real one for a player who is in the tutorial. It is a separate list that exists
 * for them alone, paid for with the practice coins and nothing else. The real listings, the real purse and the real bank are not
 * touched from here.
 */
final class TutorialAuction {
	private TutorialAuction() {
	}

	static void open(ServerPlayer player) {
		new Listing(player).open();
	}

	static @Nullable ItemStack stack(String id) {
		Item item = BuiltInRegistries.ITEM.getOptional(Identifier.parse(id)).orElse(null);
		return item == null ? null : new ItemStack(item);
	}

	private static TutorialData data(ServerPlayer player) {
		return Profiles.of(player).get(Tutorial.DATA);
	}

	/** The same lots every time the list is drawn, in the order this player's roll gives. */
	private static List<Lot> lots(TutorialData data) {
		Prize prize = PrizeRoll.byId(data.prize);
		if (prize == null) {
			prize = PrizeRoll.POOL.getFirst();
		}
		return PrizeRoll.lots(prize, new Random(data.prize.hashCode()));
	}

	private static String coins(ServerPlayer player) {
		return "&6" + Txt.num(TutorialPurse.balance(data(player)));
	}

	private static final class Listing extends PagedMenu<Lot> {
		Listing(ServerPlayer player) {
			super(player, "&8Auction House &d(practice)");
		}

		@Override
		protected List<Lot> entries() {
			return lots(data(player));
		}

		@Override
		protected Icon icon(Lot lot) {
			ItemStack stack = stack(lot.id());
			Icon icon = stack == null ? Icon.of(Items.BARRIER) : Icon.of(stack);
			return icon.name("&f" + lot.name()).lore("&7Price: &6" + Txt.num(lot.price()), "&7Seller: &fIlse", "&7Ends in: &f1h", "&8" + Words.fill("{Click} to open", Viewers.bedrock(player)));
		}

		@Override
		protected void clicked(Lot lot, ClickType click) {
			new Page(player, lot).open();
		}

		@Override
		protected void draw() {
			super.draw();
			set(4, Icon.of(Items.EMERALD).name("&dPractice coins").lore("&7You carry: " + coins(player), "&7They only work here."));
		}
	}

	private static final class Page extends Menu {
		private final Lot lot;

		Page(ServerPlayer player, Lot lot) {
			super(player, "&8Auction", 5);
			this.lot = lot;
		}

		@Override
		protected void draw() {
			ItemStack stack = stack(lot.id());
			set(13, stack == null ? Icon.of(Items.BARRIER) : Icon.of(stack));
			set(4, Icon.of(Items.PAPER).name("&6Buy it now").lore("&7Price: &6" + Txt.num(lot.price()), "&7Seller: &fIlse"));
			set(31, Icon.of(Items.EMERALD).name("&aBuy for " + Txt.num(lot.price())).lore("&7You carry: " + coins(player)),
				() -> Confirm.ask(player, "&8Buy", Icon.of(Items.EMERALD).name("&6Buy for " + Txt.num(lot.price())).lore("&f" + lot.name()), this::buy));
		}

		private void buy() {
			TutorialData data = data(player);
			if (!Flow.running(data) || data.bought) {
				return;
			}
			if (TutorialPurse.balance(data) < lot.price()) {
				Txt.send(player, "&cYou have " + Txt.num(TutorialPurse.balance(data)) + " practice coins. That costs " + Txt.num(lot.price()) + ".");
				return;
			}
			if (!lot.prize()) {
				return;
			}
			TutorialPurse.spend(data, lot.price());
			data.bought = true;
			boolean give = Flow.prizeIsGiven(data);
			ItemStack stack = stack(lot.id());
			if (give && stack != null) {
				data.prizeGiven = true;
				data.prizeTaken = true;
				player.getInventory().add(stack);
				if (!stack.isEmpty()) {
					player.drop(stack, false, Prediction.PREDICTED);
				}
			}
			Profiles.of(player).markDirty();
			Tutorial.signal(player, "bought");
			player.closeContainer();
		}
	}
}
