package com.civilcraft.items.ability.city;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class ParcelTest {
	/** A pack with so many free slots. */
	private record Pack(List<String> things, int slots) implements Parcel.Place<String> {
		static Pack of(int slots) {
			return new Pack(new ArrayList<>(), slots);
		}

		@Override
		public boolean takes(String what) {
			return things.size() < slots && things.add(what);
		}
	}

	@Test
	void itGoesToWhomItIsForWhenThereIsRoom() {
		Pack friend = Pack.of(1), sender = Pack.of(1), ground = Pack.of(9);
		Parcel<String> parcel = new Parcel<>("cake");
		assertFalse(parcel.isHandedOver());
		assertEquals(0, parcel.handOver(friend, sender, ground));
		assertEquals(List.of("cake"), friend.things());
		assertTrue(sender.things().isEmpty() && ground.things().isEmpty());
		assertTrue(parcel.isHandedOver());
	}

	@Test
	void itComesBackWhenTheirPackIsFullAndIsLaidDownWhenBothAre() {
		Pack sender = Pack.of(1), ground = Pack.of(9);
		assertEquals(1, new Parcel<>("cake").handOver(Pack.of(0), sender, ground));
		assertEquals(List.of("cake"), sender.things());
		assertEquals(2, new Parcel<>("tea").handOver(Pack.of(0), sender, ground));
		assertEquals(List.of("tea"), ground.things());
	}

	@Test
	void nobodyGetsItTwice() {
		Pack friend = Pack.of(5), sender = Pack.of(5);
		Parcel<String> parcel = new Parcel<>("cake");
		parcel.handOver(friend, sender);
		assertEquals(-1, parcel.handOver(sender, friend));
		assertEquals(1, friend.things().size() + sender.things().size());
	}

	@Test
	void whoeverIsAskedCannotSetOffASecondHandOver() {
		Pack thief = Pack.of(5), sender = Pack.of(5);
		Parcel<String> parcel = new Parcel<>("cake");
		int took = parcel.handOver(what -> {
			assertEquals(-1, parcel.handOver(thief));
			return false;
		}, sender);
		assertEquals(1, took);
		assertTrue(thief.things().isEmpty());
		assertEquals(1, sender.things().size());
	}

	@Test
	void nothingIsLostWhenNobodyTakesIt() {
		Parcel<String> parcel = new Parcel<>("cake");
		assertEquals(-1, parcel.handOver(Pack.of(0), Pack.of(0)));
		assertFalse(parcel.isHandedOver());
		Pack later = Pack.of(1);
		assertEquals(0, parcel.handOver(later));
		assertEquals(List.of("cake"), later.things());
	}
}
