package com.civilcraft.bedrock;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class PointersTest {
	@Test
	void northIsUpTheMapAndEastIsRight() {
		assertEquals("N", Pointers.direction(0, -10));
		assertEquals("NE", Pointers.direction(10, -10));
		assertEquals("E", Pointers.direction(10, 0));
		assertEquals("SE", Pointers.direction(10, 10));
		assertEquals("S", Pointers.direction(0, 10));
		assertEquals("SW", Pointers.direction(-10, 10));
		assertEquals("W", Pointers.direction(-10, 0));
		assertEquals("NW", Pointers.direction(-10, -10));
	}

	@Test
	void anAngleAtTheEdgeOfTwoPointsRoundsToTheNearer() {
		assertEquals("N", Pointers.direction(1, -10));
		assertEquals("NE", Pointers.direction(5, -10));
	}

	@Test
	void theNearestAreListedNearestFirstUpToTheLimit() {
		List<Pointers.Spot> spots = List.of(new Pointers.Spot("&b", "Far", 300, 0), new Pointers.Spot("&a", "Near", 0, -20),
			new Pointers.Spot("&e", "Mid", 100, 0), new Pointers.Spot("&d", "Third", 0, 150));
		List<Pointers.Reading> read = Pointers.nearest(spots, 0, 0, 3, 1000);
		assertEquals(3, read.size());
		assertEquals("Near", read.get(0).spot().label());
		assertEquals(20, read.get(0).blocks());
		assertEquals("N", read.get(0).direction());
		assertEquals("Mid", read.get(1).spot().label());
		assertEquals("Third", read.get(2).spot().label());
		assertEquals("S", read.get(2).direction());
	}

	@Test
	void nothingBeyondTheRangeIsListed() {
		List<Pointers.Spot> spots = List.of(new Pointers.Spot("&b", "Far", 300, 0), new Pointers.Spot("&a", "Near", 10, 0));
		List<Pointers.Reading> read = Pointers.nearest(spots, 0, 0, 5, 100);
		assertEquals(1, read.size());
		assertEquals("Near", read.get(0).spot().label());
		assertTrue(Pointers.nearest(spots, 0, 0, 5, 5).isEmpty());
	}

	@Test
	void aLineReadsColourNameDistanceAndDirection() {
		Pointers.Reading read = Pointers.nearest(List.of(new Pointers.Spot("&b", "Home", 0, 42)), 0, 0, 1, 100).get(0);
		assertEquals("&bHome &f42m &7S", read.text());
	}

	@Test
	void distanceIsFromWhereThePlayerStands() {
		Pointers.Reading read = Pointers.nearest(List.of(new Pointers.Spot("&b", "Home", 103, -50)), 100, -50, 1, 100).get(0);
		assertEquals(3, read.blocks());
		assertEquals("E", read.direction());
	}
}
