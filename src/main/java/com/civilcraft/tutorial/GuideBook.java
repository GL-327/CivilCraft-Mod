package com.civilcraft.tutorial;

import java.util.List;
import java.util.Locale;
import org.jspecify.annotations.Nullable;

/**
 * Everything the walk shows and what lies past it, to look up afterwards: a topic to a subject and a few short lines to a topic. The
 * marks in braces are those of the steps. Nothing here needs a running game.
 */
final class GuideBook {
	/** {@code item} is the icon and {@code command} is what opens the thing, without its slash, or empty when no command does. */
	record Topic(String id, String item, String title, String command, List<String> lines) {
	}

	static final List<Topic> TOPICS = List.of(
		of("menu", "compass", "The menu", "cc",
			"Everything you can open is in one menu. To open it, {menu}. Typing /cc does the same.",
			"The magnifying glass in its bottom row finds a page by its name."),
		of("stats", "paper", "Your stats", "stats",
			"Health, defense and mana stand over your hotbar. Gear, skills, pets and levels all raise them.",
			"/stats says where each point comes from. /level shows your file level and what raises it."),
		of("skills", "experience_bottle", "Skills", "skills",
			"Combat, mining, farming, foraging, fishing, alchemy and enchanting all rise as you do them.",
			"At some levels you choose a perk. It is worth a look every few levels."),
		of("orders", "map", "Work orders", "orders",
			"Three small jobs a day. Each pays coins and skill experience the moment it is done.",
			"Finish all three for a bonus that grows with every day in a row. You may swap one of them a day."),
		of("research", "beacon", "Research", "research",
			"Every branch opens recipes and bonuses for good. It takes what you gather and shows what is still missing.",
			"The sidebar says what your next one needs."),
		of("crafting", "crafting_table", "Crafting and recipes", "craft",
			"/craft is a crafting table that knows every recipe of this place.",
			"/cr shows how a thing is made and what it is good for. /upgrades shows what your gear can turn into."),
		of("stores", "emerald", "Stores and selling", "shop",
			"{Use} a store clerk or type /shop to buy. /sell turns what you carry into coins from anywhere.",
			"A store costs more than making a thing yourself, so it is there for when you are in a hurry."),
		of("auction", "bell", "The auction house", "ah",
			"Other people sell their things here and so can you. /ah has a button for it: name a price and put the thing in.",
			"What you sold and what came back waits for you under My auctions."),
		of("bank", "gold_ingot", "The bank", "bank",
			"Coins in the bank are safer than coins in your purse. Locked Savings cannot be touched for a few hours and earn interest.",
			"The bank lends as well. A better credit score means better terms."),
		of("death", "skeleton_skull", "When you die", "",
			"You are asked when you wake. Leave your things where you fell or pay a quarter of your purse and a tenth of your bank to keep them all.",
			"/death keep and /death letgo answer from chat when the menu will not show.",
			"In a copy you wake at its way in. What you leave waits six hours in a grave that only you can open."),
		of("gear", "anvil", "Gear and enchanting", "ce",
			"Look at a thing in your pack to read what it does. Many weapons have an ability of their own.",
			"The Enchanting Lectern puts enchantments on. The Reforge Anvil gives a thing a new bonus. Both stand in the Capitol. /ce lists every enchantment."),
		of("licence", "iron_pickaxe", "The Mining Licence", "",
			"It grows with every block you mine and opens one help after another: ore straight to your pack, ore that comes out smelted, torches and whole veins at once.",
			"Find it in the menu under its own name. Sneak while you mine to take a whole vein."),
		of("bounties", "iron_sword", "Bounties", "bounty",
			"Sign one, pay the fee and beat that kind of creature until it is charged. Then stand on open ground and the big one comes.",
			"Collect your pay with /bounty. Start with the easiest and bring good gear."),
		of("bosses", "dragon_head", "World bosses and the hunt", "bosses",
			"/bosses says when each world boss rises, what it does and what it drops. Go with friends.",
			"The Great Hunt comes once a week. /hunt shows the quarry and the board."),
		of("fishing", "fishing_rod", "Fishing", "tackle",
			"/tackle fits a hook, a line, a float, a sinker and bait to the rod in your hand. Each changes what bites.",
			"/fishlog keeps your best of every fish and pays for filling it."),
		of("pets", "lead", "Pets", "pets",
			"{Use} with a pet in your hand to add it to your pets. One is out at a time and it lends you its strengths.",
			"Pets level up along with you. /pets shows them all."),
		of("bags", "bundle", "Backpack and relics", "backpack",
			"/backpack is storage you carry with you. It opens anywhere.",
			"/bag holds talismans, charms and relics. They work from in there, so your pack stays free."),
		of("friends", "player_head", "Friends", "",
			"/tpa and a name asks to travel to somebody. They answer with /tpaccept and you stand still for a few seconds.",
			"Stand close and swap things with /trade and their name. /pay sends coins to anybody."),
		of("travel", "ender_pearl", "Getting around", "warp",
			"/spawn brings you to the Capitol from anywhere at home and /back takes you to where you were. /warp lists the places you can go.",
			"In the Capitol the map table and /where show you the way to anything there. The monorail runs round the whole city. {Click} a train while it stands to get on.",
			"/minimap has the map in the corner, the chart of where you have been and your waypoints."),
		of("capitol", "map", "The Capitol", "",
			"Nobody can hurt you in here and everything you need is under one roof or a short ride away.",
			"Every building stamps your City Pass the first time you walk in. /citypass shows the card and what each house sells.",
			"All the stamps together are worth the Key to the City."),
		of("tracer", "name_tag", "The File Tracer", "",
			"It finds a person. Sneak and {use} with it in your hand to name them. Then {use} and it flies a short way towards them.",
			"Follow it and send it again. It cannot find somebody who is offline, in another world or in the Capitol."),
		of("labs", "ender_eye", "Old labs", "",
			"MFLUX left its labs behind and each one has a doorway in it. A Lab Finder flies towards the nearest. {Use} with it in your hand and follow.",
			"What is missing from a ring can be found or made. A doorway that runs leads to a copy."),
		of("doorways", "lodestone", "Doorways and tunnels", "",
			"Fit the ring segments first and then the leaves. Cable, coolant and power go in as well. Use each part where it goes or on the desk. The desk starts it and chooses the copy.",
			"The desk's menu lets you unbolt it. Bolt it down at home where a ring has room and build one of your own."),
		of("copies", "filled_map", "Copies", "",
			"A copy is a world that grew out of one small thing. Each has ores, creatures and gear found nowhere else and the way home is the tunnel you came by.",
			"The sidebar says Unseen, Watched, Hunted or Found. Leave before Found unless you want to meet what lives there.",
			"Ground nobody comes to for a week grows back, loot and all. What you build close to a tunnel stays."),
		of("deeper", "ladder", "Going deeper", "research",
			"Ring Repair in /research opens the first copy of every line. Each letter further down has research of its own.",
			"What holds a copy guards a broken tunnel. Beat it, mend the tunnel with that copy's own ore and it leads down the line.",
			"The sidebar says thin near a thin point. Hold that spot against what comes through and a desk will sell you the way to the next copy."),
		of("faction", "shield", "Factions", "f",
			"A faction is free to start with /f. It holds three people and more with perks. Three quarters of them must say yes to somebody new.",
			"Members cannot hurt one another. They share progress and research and see each other on the map."),
		of("town", "white_banner", "Towns", "town",
			"A faction can found a town with a Cornerstone, away from the Capitol. /town shows your own.",
			"Build it well and people come to live in it. They make goods for caravans to carry to the Capitol. Mobs besiege it now and then, so build walls."),
		of("government", "golden_helmet", "Votes and offices", "vote",
			"A Chair, a Vice Chair and a Judge are elected. /vote opens the ballot whenever there is one.",
			"/gov shows who holds office, the taxes and what they changed. /party starts a party or joins one."),
		of("bedrock", "clock", "On a phone or a console", "bedrock",
			"Tap where others click. When a step says sneak, press the sneak button once.",
			"/bedrock aim helps your swings and arrows land. /bedrock compass puts the nearest places in the sidebar."),
		of("faults", "writable_book", "When something is wrong", "",
			"{issue}",
			"Say where you were and what you did just before. That is the part that helps most."),
		of("walk", "lectern", "The walk again", "tutorial",
			"/tutorial starts the walk round the Capitol again, from the beginning or from one of its parts."));

	private GuideBook() {
	}

	private static Topic of(String id, String item, String title, String command, String... lines) {
		return new Topic(id, "minecraft:" + item, title, command, List.of(lines));
	}

	/** The topic of that id, or the first whose title starts with or holds what was typed. Null when none does. */
	static @Nullable Topic find(String text) {
		String wanted = text.strip().toLowerCase(Locale.ROOT);
		for (Topic topic : TOPICS) {
			if (topic.id().equals(wanted)) {
				return topic;
			}
		}
		for (Topic topic : TOPICS) {
			if (!wanted.isEmpty() && topic.title().toLowerCase(Locale.ROOT).contains(wanted)) {
				return topic;
			}
		}
		return null;
	}
}
