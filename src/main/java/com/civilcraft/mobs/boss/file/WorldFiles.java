package com.civilcraft.mobs.boss.file;

import static com.civilcraft.mobs.boss.file.BossFile.line;

import com.civilcraft.mobs.boss.file.BossFile.Line;
import java.util.ArrayList;
import java.util.List;

/** The files on world bosses, hunt quarries, rift guardians, the barrow brute, sea creatures and the End. */
final class WorldFiles {
	private static final String[] ROMAN = {"I", "II", "III", "IV", "V"};

	private WorldFiles() {
	}

	static List<BossFile> all() {
		List<BossFile> files = new ArrayList<>();
		files.add(stoneColossus());
		files.add(galeTyrant());
		files.add(ashenWyrm());
		files.add(benchmark());
		files.add(highwater());
		files.add(secondSun());
		quarries(files);
		rift(files);
		files.add(barrowBrute());
		sea(files);
		files.add(dragon());
		files.add(voidwright());
		return files;
	}

	private static BossFile stoneColossus() {
		return BossFile.of("stone_colossus", "The Stone Colossus",
			"Miscopy at the scale of a landscape. Terrain stone that stood up and has not sat down.",
			line("Hammerfall", "A red circle opens on the tightest group", "Spread out so one circle does not catch the crowd"),
			line("Boulder Toss", "A red circle marks the farthest fighter", "Leave the circle. The boulder stays and gives cover"),
			line("Tremor Cross", "Four red lanes cross at its feet and turn", "Stand between the lanes and watch each turn"),
			line("Pebble Swarm", "Purple circles open on the rim of the arena", "Kill the thralls before they gather round you"),
			line("Stone Skin", "At 75, 50 and 25 percent four weak points glow", "Split up and break all four in twenty seconds, within six blocks"),
			line("Avalanche", "A huge orange circle fills the arena. A title warns", "Break the skin in time or shelter beside a boulder"));
	}

	private static BossFile galeTyrant() {
		return BossFile.of("gale_tyrant", "The Gale Tyrant",
			"Miscopy. A storm that came through as an eagle and kept the storm.",
			line("Talon Dive", "A shadow follows you, then locks as a red circle", "Move once it locks. It stays down four seconds, hit it"),
			line("Gale Wall", "A white line crosses the arena, then wind sweeps", "Put cover between you and it. Anything solid works"),
			line("Lightning Field", "Eight purple circles, the first under each fighter", "Keep off the circles. Beams fall from above"),
			line("Updraft", "Four orange circles on the ground", "Leave them. Wind throws you eight blocks up and the fall hurts"),
			line("Eye of the Storm", "At 66 and 33 percent it climbs and five totems rise", "It cannot be hurt. Stand on each totem to ground it"),
			line("Cyclone", "Thirty seconds on, a purple circle fills the arena", "Ground every totem first. If not it heals and hits all"));
	}

	private static BossFile ashenWyrm() {
		return BossFile.of("ashen_wyrm", "The Ashen Wyrm",
			"Miscopy. A burrowing thing of ash and ember. It passes through terrain and leaves none of it moved.",
			line("Cinder Breath", "An orange cone marks the floor as it rears", "Leave the cone. Six pulses over a second and a half"),
			line("Burrow and Erupt", "It dives and a crack follows one fighter", "Move once the crack stops. A red circle then erupts"),
			line("Tail Sweep", "A red half circle marks the tail tip", "Stay out of the half circle behind the body"),
			line("Meteor Shower", "Red circles land one by one on each fighter", "Keep moving. Ten circles over four seconds"),
			line("Molten Heart", "At 70, 40 and 15 percent it coils. Three vents glow", "Stand on a vent to close it. Together is faster"),
			line("Ash Nova", "If a vent stays open a purple circle fills the arena", "Close all three first. A closed vent shelters you"));
	}

	private static BossFile benchmark() {
		return BossFile.of("benchmark", "The Benchmark",
			"A survey mark the size of a hill that keeps levelling its own grid.",
			line("The Datum", "A band of light on the pillar shows a height", "Fight from a plot at that height. Elsewhere you do a quarter"),
			line("Level", "A bell rings and the plots at the datum glow", "Stand on a glowing plot. Every other plot jolts in three seconds"),
			line("Re-survey", "Pegs rise round three to five plots. An anvil rings", "Watch the pillar and move to the new datum"),
			line("Chain", "A red line marks one gutter end to end", "Stay out of the gutter. The first peg in its way stops it"),
			line("Levellers", "From the second phase two climb out of sunk plots", "Kill them. They hop toward the nearest fighter"),
			line("Condemned", "At 75, 50 and 25 percent a quarter sinks. A title says so", "Leave that quarter for good. Standing in it hurts each second"));
	}

	private static BossFile highwater() {
		return BossFile.of("highwater", "Highwater",
			"A tidal flat that kept its tide and lost its sea.",
			line("The Tide", "A bell rings sixty ticks before every change", "In water it takes a tenth. Hit it on ground the tide has left"),
			line("Breaker", "A wide red lane runs along your terrace", "Climb or step off the lane. In the open it throws you in"),
			line("Undertow", "From the second phase an orange circle on one fighter", "Leave the circle. Otherwise you are dragged to the boss"),
			line("Tidewalkers", "At each rise drowned men climb out of the floor", "Kill them. Two a phase and one more, to a limit of six"),
			line("Bollards", "The action bar counts lines out on the boss", "Use enough bollards to make it fast. It waits for the ebb"));
	}

	private static BossFile secondSun() {
		return BossFile.of("second_sun", "The Second Sun",
			"The second sunrise, come down to the ground.",
			line("Glare", "The action bar shows Glare in the light", "Stand in the shadow. Each point cuts your damage five percent"),
			line("Flare", "A large red circle fills the dial", "Be in the shadow before it ends or you are burned"),
			line("Noon", "A long wind-up. A ring with a small disc of shadow", "Go to the gnomon. After it the sun comes down for ten seconds"),
			line("Rays", "Orange lines run across the dial through each fighter", "Put shadow between you and the line. Shadow stops it"),
			line("Two-Shadows", "Orange circles open at the hour stones", "Kill the walkers. More come in later phases"),
			line("Hot Ground", "A title says the edge is hot, then the hours fall", "Stay off the marked rings. Even shadow does not save you there"));
	}

	private static void quarries(List<BossFile> files) {
		files.add(BossFile.of("thunderhoof", "Thunderhoof",
			"Hunt board entry. A ravager grown past its pen. It charges and then stamps.",
			line("Stampede", "A red lane marks the floor toward you", "Step out of the lane before it dashes"),
			line("Hoof Quake", "A red circle fills round it", "Leave the circle before it lands"),
			line("Leash", "It turns and walks back if you draw it far", "Fight it near where it stands")));
		files.add(BossFile.of("bramblemaw", "Bramblemaw",
			"Hunt board entry. A bear with the thorn country growing on its back.",
			line("Maul", "A short cone marks the floor ahead of it", "Step out of the cone. It is quick to land"),
			line("Thorn Roar", "An orange ring with a hollow middle", "Stand within two blocks of it or past six. The ring roots you"),
			line("Leash", "It turns and walks back if you draw it far", "Fight it near where it stands")));
		files.add(BossFile.of("gloomstag", "Gloomstag",
			"Hunt board entry. A stag with deepslate antlers. Seen mostly after it has left.",
			line("Antler Rush", "A red lane marks the floor toward you", "Step out of the lane before it dashes"),
			line("Shadow Bound", "A red circle marks where it will land", "Leave the circle before it lands"),
			line("Leash", "It turns and walks back if you draw it far", "Fight it near where it stands")));
		files.add(BossFile.of("ashback_boar", "Ashback Boar",
			"Hunt board entry. A boar with magma across its spine. The ground keeps its marks.",
			line("Ember Gore", "A red lane marks the floor toward you", "Step out of the lane before it dashes"),
			line("Cinder Wallow", "A red circle five blocks wide fills round it", "Leave the circle. Anyone caught burns for three seconds"),
			line("Leash", "It turns and walks back if you draw it far", "Fight it near where it stands")));
		files.add(BossFile.of("skyreaver", "Skyreaver",
			"Hunt board entry. It does not walk. Bring something that reaches.",
			line("Reaver Dive", "A shadow follows you, then locks as a red circle", "Move once it locks. It lands for two seconds, hit it then"),
			line("Wing Gust", "An orange cone marks the ground ahead of it", "Leave the cone. It throws you six blocks back"),
			line("Leash", "It turns and flies back if you draw it far", "Fight it near where it circles")));
	}

	/** One rift guardian move: its name, what warns of it and the answer. */
	private record Row(String name, String warns, String answer) {
		Line asLine() {
			return line(name, warns, answer);
		}
	}

	private static void rift(List<BossFile> files) {
		rift(files, "rimefrost", "The Hoarfrost Matron",
			new Row("Glacier Spikes", "A blue lane marks the floor toward you", "Step out of the lane. It knocks you back a little"),
			new Row("Frost Nova", "A blue circle fills round her", "Leave the circle. It slows you for three seconds"),
			new Row("Whiteout", "Six blue circles land round you one after another", "Keep moving between the circles"));
		rift(files, "thornwild", "The Briar Stag",
			new Row("Thorn Charge", "A green lane marks the floor ahead of it", "Step out of the lane. It hits hard"),
			new Row("Root Snare", "Three green circles land round you", "Keep off them. Anyone caught is rooted for a moment"),
			new Row("Bramble Wall", "A green line of thorns marks the ground between you", "Go round the line or back away"));
		rift(files, "sandglass", "The Hourkeeper",
			new Row("Sandstorm", "A sand cone marks the floor", "Leave the cone. Four pulses land over two seconds"),
			new Row("Time Slip", "A chain runs from it to you", "Get out of range before it snaps. A hit puts you back where you stood"),
			new Row("Quicksand", "Three sand circles land round you", "Keep off them. They slow you hard for four seconds"));
		rift(files, "tidewrack", "The Brinehulk",
			new Row("Tidal Surge", "A wide teal lane marks the floor toward you", "Step out of the lane. It knocks you back hard"),
			new Row("Undertow", "A teal circle spreads six blocks round it", "Stay outside or you are dragged in and crushed"),
			new Row("Coral Spikes", "Five small teal circles land round you", "Keep moving between them"));
		rift(files, "scorchland", "The Cinder Matriarch",
			new Row("Flame Pillars", "Four orange circles land round you", "Step off each circle before it lands"),
			new Row("Ember Rain", "Eight orange circles fall near you one by one", "Keep moving as each lands"),
			new Row("Heat Shield", "An orange circle fills round her", "Back off past three blocks. She cannot be hurt for five seconds"));
		rift(files, "gloomfen", "The Mirelight Crone",
			new Row("Hex Bolt", "A long thin green lane marks the floor", "Step out of the lane. It leaves you weakened"),
			new Row("Spore Cloud", "A purple circle opens at your feet", "Leave the cloud. It hurts every second for five"),
			new Row("Curse Totems", "Three green circles open at the rim", "Break the totems. She mends while any stands"));
	}

	private static void rift(List<BossFile> files, String type, String folk, Row first, Row second, Row third) {
		Row enrage = new Row("Enrage", "Chat says it is enraged late in the time limit", "Finish it before four fifths of the time is gone");
		for (int tier = 1; tier <= 5; tier++) {
			List<Line> lines = new ArrayList<>(List.of(first.asLine(), second.asLine()));
			if (tier >= 3) {
				lines.add(third.asLine());
			}
			lines.add(enrage.asLine());
			files.add(new BossFile("rift_guardian_" + type + "_" + tier, folk,
				"Rift guardian, tier " + ROMAN[tier - 1] + ". Came through a tunnel that opened by itself.", lines));
		}
	}

	private static BossFile barrowBrute() {
		return BossFile.of("barrow_brute", "Barrow Brute",
			"Test fixture. A giant zombie tuned for one person in new gear. Not a specimen.",
			line("Grave Slam", "A red circle fills round it as it rears", "Leave the circle before it lands"),
			line("Barrow Charge", "A red lane marks the floor toward you", "Step out of the lane before it dashes"),
			line("Bone Nova", "From half health an orange ring with a hollow middle", "Stand close to it or well outside the ring"),
			line("Second Wind", "At half health it speeds up. It enrages at 150 seconds", "Kill it before the clock. More fighters mean more health"));
	}

	private static void sea(List<BossFile> files) {
		sea(files, "tidal_wraith", "Tidal Wraith",
			"Catch log. Reads as a drowned person with the person taken out.",
			line("Undertow Pull", "A chain runs from it to you", "Break line of sight or range before it snaps taut"));
		sea(files, "drowned_leviathan", "Drowned Leviathan",
			"Catch log. Reads as a drowned thing that kept growing. Nobody measured it twice.",
			line("Capsize Wave", "A wide purple lane marks the water toward you", "Leave the lane before the wave runs down it"));
		sea(files, "deepmaw", "Deepmaw",
			"Catch log. A mouth with a body attached. It lunges and it is quick.",
			line("Maw Lunge", "A circle follows you, then locks in place", "Move off the circle once it locks"));
		sea(files, "hullbreaker", "Hullbreaker",
			"Catch log. Heavy enough to leap clear of the water. Do not fish it from a small boat.",
			line("Keel Crush", "A red circle six blocks wide marks its landing", "Leave the circle before it comes down"));
		sea(files, "cinderback", "Cinderback",
			"Catch log. Lava fishing. A hog of slag that vents when it is angry.",
			line("Ash Plume", "Three orange circles mark the lava round you", "Step off each circle before it vents"));
		sea(files, "pyre_serpent", "Pyre Serpent",
			"Catch log. Lava fishing. It coils and then lashes. Gloves advised.",
			line("Coil Lash", "An orange ring with a hollow middle", "Stand close to it or well outside the ring"));
		sea(files, "slag_titan", "Slag Titan",
			"Catch log. Lava fishing. The largest catch on file. It throws the lake back.",
			line("Magma Fall", "Six red circles land round the party one by one", "Keep moving off each circle"));
	}

	private static void sea(List<BossFile> files, String id, String folk, String record, Line signature) {
		files.add(BossFile.of(id, folk, record, signature,
			line("Bite", "It swings its head when you are in reach", "Stay out of reach or kill it fast"),
			line("Leash", "It stays on your bobber for three minutes", "Land it in time or it slips back under")));
	}

	private static BossFile dragon() {
		return BossFile.of("ender_dragon", "The Ender Dragon",
			"Filed as the Plug. A lid for the place where the pour ran out. The crystals hold it on and mend it.",
			line("Shardfall", "Purple circles mark the ground", "Walk out of each circle before the shard lands"),
			line("Anchor Lines", "Pink lanes run from every standing crystal to you", "Break the crystals or step aside. They are drawn again later"),
			line("Breath Lance", "From the low pass a wide lane runs from under it", "Leave the lane before the beam comes down"),
			line("Hatch", "From the low pass Gapwalkers come in from the rim", "Kill them. More come while fewer than the limit stand"),
			line("Hollow Pulse", "From the mending blue bands mark the ground in turn", "Be in the air when your band passes. Jump it"),
			line("The Unmaking", "At a quarter a white ring marks the island edge", "Stay inside the ring. It shrinks and outside it Thinning builds"));
	}

	private static BossFile voidwright() {
		return BossFile.of("end_voidwright", "The Voidwright",
			"End survey. It comes when called and carries its own tools. The records do not say who made it.",
			line("Called", "Chat says it has come to see who called", "Its level is twice yours and never under 30. Come ready"),
			line("Rift", "A purple circle opens under every player near it", "Step out before the ground comes apart. It adds Thinning"),
			line("Tether", "A pink lane runs from it to you", "Leave the lane or you are dragged along it"),
			line("Sunder", "Three purple lanes fan out toward you", "Stand in a gap. Below forty percent there are five lanes"),
			line("Raise", "Two Gapwalkers appear at its side", "Kill them. It raises no more while three stand"));
	}
}
