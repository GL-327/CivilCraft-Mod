package com.civilcraft.mobs.boss.file;

import static com.civilcraft.mobs.boss.file.BossFile.line;

import java.util.List;

/** The files on the seven bounty specimens, both tiers, and on The Understudy. */
final class SlayerFiles {
	private SlayerFiles() {
	}

	static List<BossFile> all() {
		List<BossFile> files = new java.util.ArrayList<>();
		zombie(files);
		spider(files);
		skeleton(files);
		slime(files);
		enderman(files);
		piglin(files);
		warden(files);
		files.add(understudy());
		return files;
	}

	private static void zombie(List<BossFile> files) {
		BossFile first = BossFile.of("grave_tyrant", "The Grave Tyrant",
			"CRD-001. Zombie. Recontained on request. The copy rebuilds it with the same stone every time.",
			line("Grave Slam", "A circle fills round it as it hops", "Run out of the circle before it lands"),
			line("Rot Breath", "A cone marks the floor and it growls", "Leave the cone. Staying in it adds Hunger"),
			line("Raise the Dead", "Four brown circles open on a ring round it", "Kill the thralls. It calls no more while they stand"),
			line("Gravecharge", "A red lane stretches toward you", "Step out of the lane. A wall stuns it if it hits one"),
			line("Rotting Fury", "The action bar says it moves faster", "From half health it slams more often. Keep moving"));
		files.add(first);
		files.add(first.asTier("grave_tyrant_ii", "The Grave Tyrant II",
			"CRD-001, upper grade. Recontained on request. More of the grave comes with it and the thralls hit harder.",
			line("Grave Slam", "A circle fills round it as it hops", "Run out. After half health it slams and moves faster"),
			line("Rot Breath", "A cone marks the floor and it growls", "Leave the cone. Staying in it adds Hunger"),
			line("Raise the Dead", "Four brown circles open on a ring round it", "Kill the four thralls fast. They hit hard"),
			line("Gravecharge", "A red lane stretches toward you", "Step out of the lane. A wall stuns it if it hits one"),
			line("Tomb Ring", "An orange ring with a safe middle fills", "Stand close to it or well outside the ring"),
			line("Last Rites", "A deep sound, then red circles step toward you", "Step off each circle. Bone spikes rise from it")));
	}

	private static void spider(List<BossFile> files) {
		BossFile first = BossFile.of("broodweaver", "The Broodweaver",
			"CRD-002. Spider. Recontained on request. The egg sacs are rebuilt with it and rebuilt full.",
			line("Web Volley", "Three white circles land round your feet", "Leave them. Anyone caught is stuck for a second"),
			line("Pounce", "A circle marks where it will land", "Get out of the circle. It leaps from a distance"),
			line("Brood Hatch", "Three egg sacs swell on a ring round the arena", "Hit each sac twice before it bursts into spiders"),
			line("Silk Snare", "A silk cord runs from it to you", "Break line of sight or range before the cord pulls"),
			line("Canopy Rain", "It leaps to the edge. Green circles fall on you", "Keep moving through three waves while it is away"),
			line("Venom", "Green numbers tick on you after a bite", "Avoid bites and spiderlings. Venom does not stack"));
		files.add(first);
		files.add(first.asTier("broodweaver_ii", "The Broodweaver II",
			"CRD-002, upper grade. Recontained on request. The brood is larger and it will not leave the sacs alone.",
			line("Web Volley", "Three white circles land round your feet", "Leave them. Anyone caught is stuck for a second"),
			line("Silk Snare", "A silk cord runs from it to you", "Break line of sight or range before the cord pulls"),
			line("Brood Hatch", "Three egg sacs swell on a ring round the arena", "Hit each sac twice before it bursts into spiders"),
			line("Canopy Rain", "It leaps to the edge. Green circles fall on you", "Keep moving through three waves while it is away"),
			line("Venom Nova", "A sonic hum, then a green wave rolls out", "Jump the wave as it reaches you. It is a block high"),
			line("Brood Mother", "At a quarter health three glowing sacs rise", "Break all three. It is rooted and takes half damage")));
	}

	private static void skeleton(List<BossFile> files) {
		BossFile first = BossFile.of("bone_marshal", "The Bone Marshal",
			"CRD-003. Skeleton. Recontained on request. The banner comes back each time and the file does not say whose it is.",
			line("Arrow Storm", "It shoots upward and a red circle marks you", "Leave the circle. Six volleys fall in a second and a half"),
			line("Marrow Lance", "A long thin red lane marks the floor", "Step out of the lane before the beam fires"),
			line("Bone Wall", "A line of spikes marks the ground. Archers rise", "Go round the wall and kill the archers"),
			line("Retreat Volley", "Stand at its feet and a red circle opens", "Leave the circle. It flips away and shoots from range"),
			line("Marshal's Drum", "The action bar says two sergeants join", "At half health kill the sergeants before they pin you"));
		files.add(first);
		files.add(first.asTier("bone_marshal_ii", "The Bone Marshal II",
			"CRD-003, upper grade. Recontained on request. Gold on the banner and a standing order to fire on the rim.",
			line("Arrow Storm", "It shoots upward and a red circle marks you", "Leave the circle. After half health it fires more often"),
			line("Bone Wall", "A line of spikes marks the ground. Archers rise", "Go round the wall and kill the archers"),
			line("Volley Fan", "Seven red lanes spread out toward you", "Stand in a gap between the lanes"),
			line("Retreat Volley", "Stand at its feet and a red circle opens", "Leave the circle. It flips away and shoots from range"),
			line("Marshal's Drum", "The action bar says two sergeants join", "At half health kill the sergeants before they pin you"),
			line("Last Command", "At thirty percent a war banner is planted", "Break the banner. It guards the Marshal and shells the rim")));
	}

	private static void slime(List<BossFile> files) {
		BossFile first = BossFile.of("mire_king", "The Mire King",
			"CRD-004. Slime. Recontained on request. It splits when hurt and wants the pieces back.",
			line("Belly Flop", "A shadow trails you, then locks as a red circle", "Move off the circle once it locks"),
			line("Gel Spit", "Three green circles land round you", "Leave them. Each one leaves a puddle that slows you"),
			line("Bog Pull", "A wide green circle spreads round the King", "Be out of it or sprint away. Near it you are dragged in and hit"),
			line("Princes", "At three quarters, half and a quarter it splits", "Kill the princes first. One that reaches the King heals him"));
		files.add(first);
		files.add(first.asTier("mire_king_ii", "The Mire King II",
			"CRD-004, upper grade. Recontained on request. Crowned in gold and diamond. The splitting is faster.",
			line("Belly Flop", "A shadow trails you, then locks as a red circle", "Move off the circle once it locks"),
			line("Gel Spit", "Three green circles land round you", "Leave them. Each one leaves a puddle that slows you"),
			line("Bog Pull", "A wide green circle spreads round the King", "Be out of it or sprint away. Near it you are dragged in and hit"),
			line("Royal Quake", "A hum, then three rings roll out sixteen ticks apart", "Jump each ring as it reaches you"),
			line("Crownfall", "A big red circle on you. It hops, the crown falls", "Leave the circle. Quicksand stays where it lands"),
			line("Princes", "At three quarters, half and a quarter it splits", "Kill the princes first. One that reaches the King heals him")));
	}

	private static void enderman(List<BossFile> files) {
		BossFile first = BossFile.of("riftwalker", "The Riftwalker",
			"CRD-005. Enderman. Recontained on request. It does not keep one shape for long.",
			line("Blink Strike", "It vanishes and a purple circle opens behind you", "Move at once. The circle is the only warning"),
			line("Void Lances", "Five purple lanes fan out toward you", "Stand in a gap between the lanes"),
			line("Null Rift", "Three purple orbs gather near you and hum", "Leave the orbs. They drag you in just before they burst"),
			line("Phase Swap", "A chain links it to you, then you trade places", "Break the chain. Lances line up on the new spot"),
			line("Shattered Step", "At half health two mirrors stand beside it", "Only the real one leaves a trail. Break mirrors, they burst"));
		files.add(first);
		files.add(first.asTier("riftwalker_ii", "The Riftwalker II",
			"CRD-005, upper grade. Recontained on request. There is a hole in the middle of it that the copy keeps open.",
			line("Blink Strike", "It vanishes and a purple circle opens behind you", "Move at once. Mirrors strike too, break them"),
			line("Null Rift", "Three purple orbs gather near you and hum", "Leave the orbs. They drag you in just before they burst"),
			line("Phase Swap", "A chain links it to you, then you trade places", "Break the chain. Lances line up on the new spot"),
			line("Shattered Step", "At half health two mirrors stand beside it", "Only the real one leaves a trail. Break mirrors, they burst"),
			line("Rift Collapse", "It goes to the centre and two quarters darken", "Stand in a quarter that is still light"),
			line("Event Horizon", "At thirty percent it rises and a hole opens", "Break the three rim anchors. It cannot be hurt for six seconds")));
	}

	private static void piglin(List<BossFile> files) {
		BossFile first = BossFile.of("gilded_warlord", "The Gilded Warlord",
			"CRD-007. Piglin. Recontained on request. The tribute it collects is never itemised.",
			line("Gold Cleave", "A wide red cone marks the floor ahead of it", "Leave the cone. From half health a second one hits behind"),
			line("War Charge", "A red lane stretches toward you", "Step out of the lane. A wall or tree stuns it and it takes more"),
			line("Call Tribute", "Gold circles open at the rim and guards step out", "Kill the crossbow guards. It calls no more while they stand"),
			line("Coin Toss", "Five red circles mark the ground round you", "Keep moving. Gold blocks fall on each"),
			line("Gilded Fury", "The action bar says Gilded Fury", "It swings twice from half health. Hit it after the second swing"));
		files.add(first);
		files.add(first.asTier("gilded_warlord_ii", "The Gilded Warlord II",
			"CRD-007, upper grade. Recontained on request. The collection has grown and so has the guard.",
			line("Gold Cleave", "A wide red cone marks the floor ahead of it", "Leave the cone. From half health a second one hits behind"),
			line("War Charge", "A red lane stretches toward you", "Step out of the lane. A wall or tree stuns it and it takes more"),
			line("Call Tribute", "Gold circles open at the rim and guards step out", "Kill the crossbow guards. They hit harder at this grade"),
			line("Coin Toss", "Five red circles mark the ground round you", "Keep moving. Gold blocks fall on each"),
			line("Treasury Collapse", "A grid of gold squares marks the ground round it", "Stand on a square that stays dark. Five erupt in spikes"),
			line("Warlord's Ransom", "At thirty percent two tribute chests appear", "Break both chests. Until then it takes a quarter damage")));
	}

	private static void warden(List<BossFile> files) {
		BossFile first = BossFile.of("deepsworn", "The Deepsworn",
			"CRD-006. Warden. Recontained on request. It answers sound, so the file asks for quiet.",
			line("Sonic Lance", "A long red lane marks the floor and it hums", "Leave the lane. Past half health three come in a row"),
			line("Seismic Stomp", "A red circle fills round its feet", "Leave the circle. A hit throws you three blocks up"),
			line("Echo Hunt", "A ring shrieks out, then it listens for six seconds", "Stand still and quiet. Sprinting and hitting draw its charge"),
			line("Sculk Bloom", "Four teal circles open near you", "Do not stand on the sculk. It burns for six seconds"),
			line("Deep Silence", "At half health Darkness falls on you and it speeds up", "Trust the lane marks. It moves a quarter faster"));
		files.add(first);
		files.add(first.asTier("deepsworn_ii", "The Deepsworn II",
			"CRD-006, upper grade. Recontained on request. It has gone further down and it takes the ground with it.",
			line("Sonic Lance", "A long red lane marks the floor and it hums", "Leave the lane. Past half health three come in a row"),
			line("Seismic Stomp", "A red circle fills round its feet", "Leave the circle. A hit throws you three blocks up"),
			line("Echo Hunt", "A ring shrieks out, then it listens for six seconds", "Stand still and quiet. Sprinting and hitting draw its charge"),
			line("Resonance Cascade", "A teal circle at its feet, then three shells roll out", "Sneak as one passes to halve it. Keep off sculk"),
			line("Deep Silence", "At half health Darkness falls on you and it speeds up", "Trust the lane marks. It moves a quarter faster"),
			line("The Deep Calls", "At a quarter it sinks into the ground", "Cannot be hit. Three circles chase you and lock one by one")));
	}

	private static BossFile understudy() {
		return BossFile.of("the_understudy", "The Understudy",
			"Subject of the first project. Still on the books and still being shown things. Recontained on request.",
			line("Rescan", "It stops and studies the kind of damage you use", "Switch kinds. Another kind in time breaks the study"),
			line("Habits", "A lamp lights when it learns something about you", "Staying far or off the ground teaches it a lunge or a slam"),
			line("Counters", "A lamp lights. The action bar says Wounded", "Heal in small amounts. Hits Defense absorbs grow true damage"),
			line("Playback", "A marked area in the colour of your last ability", "Leave it. A slow ability comes back as a ring with a safe middle"),
			line("Drawers and Ink", "From three quarters circles drop on you. Later ink pools", "Keep moving. Leave each pool, it hurts for six seconds"),
			line("Last Fitting", "At a quarter a huge ring with a hollow centre", "Stand inside the hollow. It strikes faster from here"));
	}
}
