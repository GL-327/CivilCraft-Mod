package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.land.Columns;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4fc;
import org.joml.Vector3f;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The mountain of E12 as somebody finds it who walks: the lake, the road to the last block of it, what stands along it and the way of the column up it. */
class CrossingTest {
	private static final int MIN_Y = -64, HEIGHT = 384;
	private static CrossingLand land;
	/** The columns looked at last. All of them together are more than the other tests leave room for. */
	private static final Map<Long, BlockState[]> COLUMNS = new LinkedHashMap<>(16, 0.75f, true) {
		@Override
		protected boolean removeEldestEntry(Map.Entry<Long, BlockState[]> eldest) {
			return size() > 24000;
		}
	};

	@BeforeAll
	static void start() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
		land = CrossingPictureTest.land();
	}

	@AfterAll
	static void end() {
		COLUMNS.clear();
		land = null;
	}

	private static BlockState at(int x, int y, int z) {
		return COLUMNS.computeIfAbsent((long) x << 32 | z & 0xFFFFFFFFL, key -> Columns.one(land, x + land.x, z + land.z, MIN_Y, HEIGHT))[y - MIN_Y];
	}

	private static boolean solid(int x, int y, int z) {
		return !at(x, y, z).getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty();
	}

	/** Room for a body, with a finger of snow on the floor or without. */
	private static boolean open(int x, int y, int z) {
		var shape = at(x, y, z).getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
		return shape.isEmpty() || shape.max(Direction.Axis.Y) < 0.3;
	}

	/** From where people come in, over the ice, up all six ramps, round the last turn and down to the yard of the inn, on foot. */
	@Test
	void somebodyCanWalkFromTheLakeToTheInn() {
		Stride walk = new Stride(land, land.x - 720, land.z - 440, land.x + 760, land.z + 150, MIN_Y, HEIGHT);
		int y = land.surface(land.x + CrossingLand.ARRIVAL_X, land.z + CrossingLand.ARRIVAL_Z) + 1;
		assertTrue(walk.walk(new BlockPos(land.x + CrossingLand.ARRIVAL_X, y, land.z + CrossingLand.ARRIVAL_Z)), "nobody can stand where people come in, at " + y);
		List<String> missed = new ArrayList<>();
		for (double s = 6; s < CrossingRoad.OVER - 6; s += 4) {
			for (double v : new double[] {-9, -5, 0, 5, 9}) {
				Vec3 at = CrossingRoad.at(s, v);
				if (!walk.near(BlockPos.containing(at.x + land.x, at.y + 0.2, at.z + land.z), 1)) {
					missed.add((int) s + "/" + (int) v);
				}
			}
		}
		assertTrue(missed.isEmpty(), "never came to " + missed.size() + " places of the road: " + missed.stream().limit(12).toList());
		for (int bend = 0; bend < 5; bend++) {
			Vec3 middle = CrossingRoad.round(bend);
			assertTrue(walk.near(BlockPos.containing(middle.x + land.x, middle.y, middle.z + land.z), 2), "no way to the middle of turning place " + bend);
		}
		assertTrue(walk.near(new BlockPos(land.x + CrossingLand.YARD_X, CrossingLand.YARD, land.z + CrossingLand.YARD_Z), 2), "no way to the inn");
		assertTrue(walk.near(new BlockPos(land.x + CrossingLand.FEATHER_X + 3, CrossingLand.FEATHER, land.z + CrossingLand.FEATHER_Z), 3), "no way to the hole of the feather");
		for (CrossingWorks.Shed shed : land.works.sheds()) {
			assertTrue(walk.near(shed.low().offset(land.x + 5, 0, land.z + 2), 1), "no way under the roof at " + shed.low());
		}
		for (CrossingWorks.Landing landing : land.works.landings()) {
			assertTrue(walk.near(new BlockPos(land.x + landing.x(), landing.floor(), land.z + landing.to()), 1), "no way to the end of the landing at " + landing.x());
		}
		// The hollows are for riders. Somebody on foot looks up at them, unless he finds the one that can be climbed down to.
		long open = CrossingWall.noses().stream().filter(nose -> walk.near(new BlockPos(land.x + nose.x(), nose.floor(), land.z + (int) nose.lip(nose.x()) - 6), 2)).count();
		assertTrue(open < 2, open + " hollows can be walked into");
	}

	/** The road is as long and as high as it was meant to be, no steeper anywhere than a pack horse likes, and round enough for a board forty four long. */
	@Test
	void theRoadIsWhatItWasMeantToBe() {
		assertEquals(360, CrossingRoad.high(CrossingRoad.LONG) - CrossingRoad.high(0), 1.5);
		for (double s = 0; s < CrossingRoad.LONG - 14; s += 5) {
			double grade = (CrossingRoad.high(s + 5) - CrossingRoad.high(s)) / 5, turn = Math.abs(Math.IEEEremainder(CrossingRoad.heading(s + 4) - CrossingRoad.heading(s), Math.PI * 2)) / 4;
			assertTrue(grade > -0.001 && grade < 0.17, "too steep at " + s + ": " + grade);
			assertTrue(turn < 1 / 44.0, "too tight at " + s + ": " + 1 / turn);
		}
	}

	/** Wherever one of them is on his way up, nothing of the mountain and nothing people have built on it is in his way. */
	@Test
	void theColumnHasRoom() {
		Set<String> hit = new HashSet<>();
		for (double s = 60; s < CrossingRoad.LONG + 60; s += 9.7) {
			for (int side = -1; side <= 1; side += 2) {
				Vec3 ground = CrossingRoad.at(s, side * 3.6);
				double heading = CrossingRoad.heading(s), slope = Math.atan2(CrossingRoad.high(s + 8) - CrossingRoad.high(s - 8), 16);
				for (double a = -20; a <= 26; a += 1.5) {
					for (double h = a < -15 ? 12 : a > 15 ? 3.5 : 1.8; h < 78; h += h < 12 ? 1 : 3) {
						double thick = h < 24 && a > -15 && a < 15 ? 2.4 : h < 41 ? 1.4 : a > -13.3 && a < 11.1 ? 2.5 : -1;
						for (double b = -thick; b <= thick; b += thick / 2) {
							Vec3 at = ground.add(Elephant.place(heading, slope, a, h, b));
							int y = (int) Math.floor(at.y);
							if (y < MIN_Y + HEIGHT - 1 && solid((int) Math.floor(at.x), y, (int) Math.floor(at.z)) && !(h < 3 && at(((int) Math.floor(at.x)), y, (int) Math.floor(at.z)).toString().contains("snow"))) {
								hit.add((int) s + (side < 0 ? " left" : " right") + " hits " + at((int) Math.floor(at.x), y, (int) Math.floor(at.z)).getBlock() + " at " + (int) Math.floor(at.x) + " " + y + " " + (int) Math.floor(at.z));
							}
						}
					}
				}
			}
		}
		if (!hit.isEmpty()) {
			Map<String, Integer> kinds = new java.util.TreeMap<>();
			hit.forEach(h -> kinds.merge(h.substring(h.indexOf(' ')).replaceAll(" at .*", ""), 1, Integer::sum));
			kinds.forEach((k, v) -> System.out.println("hit " + k + " " + v + " first " + hit.stream().filter(h -> h.contains(k)).sorted().findFirst().get()));
		}
		assertTrue(hit.isEmpty(), hit.size() + " places: " + hit.stream().sorted().limit(14).toList());
	}

	/** From the wall of a castle somebody can step into each hollow and on to each landing, and from every hollow there is a way down that is no way up. */
	@Test
	void aRiderCanStepOffWhereHeShould() {
		assertTrue(CrossingWall.noses().size() >= 7, "only " + CrossingWall.noses().size() + " hollows");
		for (CrossingWall.Nose nose : CrossingWall.noses()) {
			double along = CrossingRoad.across(nose.ramp(), nose.x() + 0.5), road = CrossingRoad.at(along).z, wall = road - 3.6 - 2.5 / Math.abs(Math.cos(CrossingRoad.heading(along)));
			assertEquals(CrossingRoad.high(along) + ElephantCastle.WALK, nose.floor(), 1.2, "the floor of the hollow at " + nose.x());
			int lip = (int) wall;
			while (lip > wall - 12 && !solid(nose.x(), nose.floor() - 1, lip)) {
				lip--;
			}
			assertTrue(wall - lip - 1 < 3.1, "the step to the hollow at " + nose.x() + " is " + (wall - lip - 1));
			assertTrue(open(nose.x(), nose.floor(), lip) && open(nose.x(), nose.floor() + 1, lip), "the mouth of the hollow at " + nose.x() + " is shut");
			int mast = nose.x() + 8, z = -9999, ore = 0;
			for (int k = lip - 8; k <= lip + 2; k++) {
				if (at(mast, nose.floor(), k).getBlock() instanceof LadderBlock) {
					z = k;
				}
			}
			assertTrue(z > -9999, "no ladder at " + nose.x());
			int y = nose.floor();
			while (at(mast, y, z).getBlock() instanceof LadderBlock) {
				y--;
			}
			double under = CrossingRoad.high(CrossingRoad.across(nose.ramp(), mast + 0.5));
			assertTrue(y + 1 - under > 3 && y + 1 - under < 5, "the ladder at " + nose.x() + " ends " + (y + 1 - under) + " over the road");
			for (int dx = -12; dx <= 12; dx++) {
				for (int dy = -2; dy < 9; dy++) {
					for (int dz = -18; dz < 3; dz++) {
						String block = at(nose.x() + dx, nose.floor() + dy, lip + dz).toString();
						ore += block.contains("lapis_ore") || block.contains("gold_ore") ? 1 : 0;
					}
				}
			}
			assertTrue(ore > 8, "only " + ore + " ore in the hollow at " + nose.x());
		}
		assertEquals(5, land.works.landings().size());
		for (CrossingWorks.Landing landing : land.works.landings()) {
			double along = CrossingRoad.across(landing.ramp() - 1, landing.x() + 0.5), wall = CrossingRoad.at(along).z - 3.6 - 2.5 / Math.abs(Math.cos(CrossingRoad.heading(along)));
			assertTrue(wall - landing.to() - 1 < 3 && wall - landing.to() - 1 > 0.4, "the step from the landing at " + landing.x() + " is " + (wall - landing.to() - 1));
			assertEquals(CrossingRoad.high(along) + ElephantCastle.WALK, landing.floor(), 2.6, "the floor of the landing at " + landing.x());
		}
	}

	/** Snow goes down and never up, crosses the road where it is said to and puts people down on something. */
	@Test
	void theSnowComesDownWhereTheRoadIs() {
		assertTrue(Chutes.all().size() >= 15, Chutes.all().size() + " ways down");
		for (Chutes.Chute chute : Chutes.all()) {
			String where = "the snow of ramp " + chute.ramp() + " gully " + chute.gully();
			for (int i = 1; i < chute.line().size(); i++) {
				assertTrue(chute.line().get(i).y <= chute.line().get(i - 1).y + 0.01, where + " goes up");
			}
			assertTrue(chute.meets(chute.at((chute.enters() + chute.leaves()) / 2).x, chute.road().y + 1, chute.at((chute.enters() + chute.leaves()) / 2).z), where + " misses the road");
			assertTrue(chute.leaves() - chute.enters() > 20 && chute.length() > chute.leaves(), where);
			Vec3 end = chute.line().getLast();
			boolean ground = false;
			for (int down = 0; down < 5; down++) {
				ground |= solid((int) Math.floor(end.x), (int) Math.floor(end.y) - down, (int) Math.floor(end.z));
			}
			assertTrue(ground, where + " ends in the air at " + end);
			for (CrossingWorks.Shed shed : land.works.sheds()) {
				assertTrue(shed.ramp() != chute.ramp() || Math.abs(shed.low().getX() + 5 - chute.road().x) > Chutes.WIDE + 4, "a roof stands in " + where);
			}
		}
	}

	/** What the land says about its height is what it lays. */
	@Test
	void theGroundIsWhereItIsSaidToBe() {
		Random random = new Random(3);
		int wrong = 0, asked = 0;
		StringBuilder first = new StringBuilder();
		for (int i = 0; i < 3000; i++) {
			int x = random.nextInt(2000) - 1000, z = random.nextInt(1100) - 700;
			if (SetPiece.anyCovers(land.pieces(), x + land.x, z + land.z)) {
				continue;
			}
			BlockState[] column = Columns.one(land, x + land.x, z + land.z, MIN_Y, HEIGHT);
			int top = HEIGHT - 1;
			while (top > 0 && (column[top].isAir() || column[top].getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty() || column[top].getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).max(Direction.Axis.Y) < 0.99)) {
				top--;
			}
			asked++;
			if (Math.abs(top + MIN_Y - land.surface(x + land.x, z + land.z)) > 1) {
				wrong++;
				if (first.length() < 300) {
					first.append(' ').append(x).append(' ').append(z).append(" is ").append(top + MIN_Y).append(" said ").append(land.surface(x + land.x, z + land.z)).append(';');
				}
			}
		}
		assertTrue(wrong < asked / 200, wrong + " of " + asked + " wrong:" + first);
	}

	/** People step out on level ground with nothing in front of them, and the yard of the inn is flat. */
	@Test
	void theDoorwayAndTheYardAreLevel() {
		for (int dx = -14; dx <= 14; dx++) {
			for (int dz = -2; dz <= 15; dz++) {
				assertEquals(-58, land.surface(land.x + CrossingLand.ARRIVAL_X + dx, land.z + CrossingLand.ARRIVAL_Z + dz), 1, dx + " " + dz);
			}
		}
		for (int dx = -48; dx <= 48; dx += 3) {
			for (int dz = -36; dz <= 36; dz += 3) {
				if (Math.hypot(dx, dz) < 59) {
					assertEquals(CrossingLand.YARD - 1, land.surface(land.x + CrossingLand.YARD_X + dx, land.z + CrossingLand.YARD_Z + dz), 1, dx + " " + dz);
				}
			}
		}
	}

	/** The painted wall lies where the rock does. The game gives every sheet the light of a top, or each would be as dark as it is steep and they would show side by side. */
	@Test
	void thePaintedWallLiesInTheLight() throws IOException {
		assertTrue(read("/assets/civilcraft/models/item/crossing/far_0.json").contains("\"angle\":" + -Math.round(Math.toDegrees(CrossingFar.LIES)) + "}"), "the models lie back by another angle");
		float high = (float) Math.cos(CrossingFar.LIES), deep = (float) -Math.sin(CrossingFar.LIES);
		for (CrossingFar.Sheet sheet : CrossingFar.sheets()) {
			Matrix4fc laid = CrossingFar.upright(sheet.corner(), sheet.along(), sheet.up()).getMatrix();
			for (int i = 0; i < 4; i++) {
				Vec3 want = sheet.corner().add(sheet.along().scale(i & 1)).add(sheet.up().scale(i >> 1));
				Vector3f is = laid.transformPosition(new Vector3f(i & 1, (i >> 1) * high, (i >> 1) * deep));
				assertTrue(want.distanceTo(new Vec3(is.x, is.y, is.z)) < 0.05, "corner " + i + " of sheet " + sheet.number() + " is at " + is + " and not at " + want);
			}
			Vector3f light = new Matrix3f(laid).invert().transpose().transform(new Vector3f(0, 1, 0)).normalize();
			assertTrue(light.y > 0.999, "sheet " + sheet.number() + " is lit from " + light);
		}
	}

	/** The lengthsman has written down how many stakes and lamps his road has. Somebody will count them. */
	@Test
	void theLengthsmanCanCount() throws IOException {
		String said = read("/data/civilcraft/structure_specs/crossing_lengthsman.json"), right = "Stakes: " + land.works.stakes() + ". Lamps: " + land.works.lamps().size() + ".";
		assertTrue(said.contains(right), "he does not say: " + right);
	}

	private static String read(String file) throws IOException {
		try (InputStream in = CrossingTest.class.getResourceAsStream(file)) {
			return new String(in.readAllBytes(), StandardCharsets.UTF_8);
		}
	}
}
