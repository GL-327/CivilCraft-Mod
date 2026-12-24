package com.civilcraft.items.content;

import static com.civilcraft.stats.Stat.CRIT_DAMAGE;
import static com.civilcraft.stats.Stat.DAMAGE;
import static com.civilcraft.stats.Stat.HEALTH;
import static com.civilcraft.stats.Stat.STRENGTH;

import com.civilcraft.items.Ability;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Look;
import com.civilcraft.items.Maces;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Source;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.slayer.Gear;
import java.util.function.Predicate;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * The goods of the city. Most houses of the Capitol sell one thing that nobody else has, to anybody with the stamp of the house on
 * their City Pass ({@code CityPass} holds the prices). Twelve are things to use and three are things to hit with, and the Key to
 * the City comes with the last stamp and is not sold at all. What they do is in {@code items/ability/city}.
 *
 * <p>The three weapons keep to what a crafted one of their tier does: the gavel and the tuna are level with the Bollard Maul over a
 * whole fight and the pan sits a step under the Peg Mallet, because it also cooks.
 */
final class CityGear {
	private CityGear() {
	}

	static void register() {
		City.init();
		travel();
		tools();
		fights();
		weapons();
		ItemTags.file("City made | Not for field issue", City.WHISTLE, City.BOOK, City.SKY, City.GAVEL, City.COIN, City.POST, City.BELL, City.COG, City.MARROW,
			City.FLAG, City.PASS, City.CHALK, City.TUNA, City.LINE, City.PAN, City.KEY);
	}

	/** One of the things to use. A store pays a quarter of what the house asks for it. */
	private static CustomItem goods(String id, String name, Rarity rarity, int tier, Item base, long price, String... lore) {
		return CustomItem.of(id, name, ItemKind.CONSUMABLE, rarity).look(Look.of(base).model(id)).stack(1).lore(lore).tier(tier).source(Source.SHOP).sell(price / 4);
	}

	private static Ability use(String name, String text, Predicate<AbilityUse> handler) {
		return Ability.of(name, Trigger.RIGHT_CLICK, text, handler);
	}

	private static void travel() {
		goods(City.WHISTLE, "Handcar Whistle", Rarity.EPIC, 3, Items.IRON_NUGGET, 24_000,
			"&7Blown once for a car and twice for the brakes.", "&7The drivers in the train hall look up when they hear it.")
			.ability(use("All Aboard", "A small rail car rolls up under you on a beam that lays itself. It goes where you look for 8s and stops at walls. Sneak to get off.", City::blowWhistle)
				.mana(60).cooldown(30))
			.register();
		goods(City.FLAG, "Second Wind", Rarity.EPIC, 3, Items.STICK, 30_000,
			"&7Set down where a bout begins, so that both sides know.", "&7Nobody in the practice yard has ever asked for a third.")
			.ability(use("Plant", "Plants a small flag. Use it again within 20s and you are back at the flag, with the health you had there if that was more.", City::plantFlag)
				.mana(50).cooldown(30))
			.register();
		goods(City.CHALK, "Door Chalk", Rarity.LEGENDARY, 4, Items.QUARTZ, 80_000,
			"&7Used in the Doorway Hall to mark where a door would go.", "&7On some mornings the marks had already been walked through.")
			.ability(use("Draw a Door", "Draws a door on the wall you point at. Draw a second one within a minute and up to 96 blocks away and both open for 60s. Anybody can walk into one and out of the other.",
				City::draw).mana(40))
			.register();
		CustomItem.of(City.KEY, "Key to the City", ItemKind.CONSUMABLE, Rarity.MYTHIC).look(Look.of(Items.TRIAL_KEY).model(City.KEY)).stack(1)
			.lore("&7Cut for one person, once, with every house in the city as a witness.", "&7It fits no lock. It has never needed one.")
			.ability(use("Come In", "Turned in the air it folds open a doorway to the Capitol for 20s. Anybody may walk through. &f/back &7works afterwards.", City::turnKey).cooldown(60))
			.drawnEmptyWhen(City::isOut)
			.tier(5).source(Source.EVENT).sell(0).register();
	}

	private static void tools() {
		goods(City.POST, "The Last Post", Rarity.RARE, 2, Items.PAPER, 12_000,
			"&7Folded out of an envelope that never found its address.", "&7It has not been late since.")
			.ability(use("Post", "Hold what you want to send in your other hand and pick a player who is online. The bird takes it to them wherever they are.", City::post).cooldown(5))
			.register();
		goods(City.COG, "Spare Minute", Rarity.RARE, 2, Items.CLOCK, 20_000,
			"&7The engine in the Machine Hall gains a little every day.", "&7They take it out before it adds up.")
			.ability(use("Wind Forward", "Set on a furnace, blast furnace, smoker, campfire, brewing stand or crop. A minute passes there in 3s.", City::windForward).mana(30).cooldown(20))
			.register();
		goods(City.LINE, "Party Line", Rarity.RARE, 2, Items.BRICK, 8_000,
			"&7Everybody on the line can hear you. That is what it is for.", "&7Please do not breathe into it.")
			.ability(use("Ring Round", "A pillar of light stands where you look, up to 64 blocks away, for 20s. Your party and your faction see it with your name and how far it is.", City::putUpLight)
				.mana(20).cooldown(10))
			.register();
		goods(City.BELL, "Closing Bell", Rarity.RARE, 2, Items.GOLD_INGOT, 16_000,
			"&7It ends the day on the floor of the Exchange.", "&7Everybody stops what they were doing, whatever it was.")
			.ability(use("Closing Time", "Everything within 10 blocks that is after somebody loses interest for 4s and turns away. Bosses only for 1s.", City::ringClosing).mana(45).cooldown(20))
			.register();
	}

	private static void fights() {
		goods(City.BOOK, "Overdue Book", Rarity.RARE, 2, Items.BOOK, 18_000,
			"&7Nine years late. It would like to go home and it is in a mood.", "&7The slip in it is for the fine.")
			.ability(use("Read Aloud", "Throws the book open up to 14 blocks away. For 4s its pages cut and slow every enemy within 5 blocks. Then it claps shut and comes back.", City::throwBook)
				.mana(60).cooldown(14))
			.drawnEmptyWhen(City::isOut)
			.register();
		goods(City.COIN, "Small Change", Rarity.EPIC, 3, Items.GOLD_NUGGET, 22_000,
			"&7The first coin the Bank ever gave out.", "&7The door had to be made wider afterwards.")
			.ability(use("Heads", "Flicks the coin. It grows as it rolls until it is taller than you, runs 20 blocks along the ground and bowls enemies aside.", City::flickCoin)
				.mana(50).cooldown(9))
			.drawnEmptyWhen(City::isOut)
			.register();
		goods(City.PASS, "Visitor's Pass", Rarity.EPIC, 3, Items.NAME_TAG, 28_000,
			"&7Whoever wears it is a guest and is looked after as one.", "&7Visiting hours are short.")
			.ability(use("Visiting Hours", "Throws the padlock. A glass cell snaps shut round the creature it hits for 5s. It cannot move or hit and can still be hit. A boss gets out after 1s.", City::tossLock)
				.mana(60).cooldown(25))
			.drawnEmptyWhen(City::isOut)
			.register();
		goods(City.SKY, "Pocket Sky", Rarity.LEGENDARY, 4, Items.HEART_OF_THE_SEA, 45_000,
			"&7One night over the hill, taken down and folded.", "&7Two stars came loose on the way and are still in there.")
			.ability(use("Clear Night", "A dome of night sky 6 blocks wide opens where you stand for 12s. Friends inside heal. Six stars fall, each on an enemy near the dome.", City::openSky)
				.mana(100).cooldown(45))
			.register();
		goods(City.MARROW, "Old Marrow's Bell", Rarity.LEGENDARY, 4, Items.COPPER_INGOT, 50_000,
			"&7She wore it on the long walk in from the edge of the site.", "&7Ring it and stand still. She remembers how this goes.")
			.ability(use("Come Along", "Old Marrow rises behind you and runs 26 blocks the way you look. She tramples what is in front of her. Stand in her way and she carries you along.", City::ringForMarrow)
				.mana(90).cooldown(35))
			.register();
	}

	private static void weapons() {
		CustomItem.of(City.GAVEL, "Going, Going, Gone", ItemKind.MACE, Rarity.EPIC).look(Look.of(Items.MACE).model(City.GAVEL))
			.stats(DAMAGE, 410, STRENGTH, 155, CRIT_DAMAGE, 20).attackSpeed(0.8)
			.ability(Maces.smash())
			.ability(Ability.of("Any More Bids", Trigger.ON_HIT, "Hits on the same target within 6s are counted out loud. The third one deals 3x damage and the lot is sold.", Gear::onEvents))
			.lore("&7Too big for the desk it was made for.", "&7The bidding went up all the same.")
			.tier(3).source(Source.SHOP).sell(15_000).register();
		CustomItem.of(City.TUNA, "The One That Got Away", ItemKind.MACE, Rarity.EPIC).look(Look.of(Items.MACE).model(City.TUNA))
			.stats(DAMAGE, 385, STRENGTH, 150, HEALTH, 30)
			.ability(Maces.smash())
			.ability(Ability.of("Slap", Trigger.ON_HIT, "Every third slap on the same target deals 1.5x damage and sends it flying. Bosses are only pushed.", Gear::onEvents))
			.lore("&7As long as you are. It was longer when they told it.", "&7Hold it by the tail.")
			.tier(3).source(Source.SHOP).sell(6_500).register();
		CustomItem.of(City.PAN, "Warming Pan", ItemKind.MACE, Rarity.RARE).look(Look.of(Items.MACE).model(City.PAN))
			.stats(DAMAGE, 240, STRENGTH, 95, HEALTH, 20).attackSpeed(1.2)
			.ability(Maces.smash())
			.ability(Ability.of("Dinner Bell", Trigger.ON_HIT, "Every hit rings out like a bell.", Gear::onEvents))
			.ability(Ability.of("Sit Down", Trigger.SNEAK_RIGHT_CLICK, "Sit by a small fire for 3s. If nothing hits you, breakfast heals 20% of your health.", City::makeBreakfast).cooldown(30))
			.drawnEmptyWhen(City::isOut)
			.lore("&7It has done breakfast at the inn since there was an inn.", "&7The dent is from a guest who would not pay.")
			.tier(2).source(Source.SHOP).sell(3_500).register();
	}
}
