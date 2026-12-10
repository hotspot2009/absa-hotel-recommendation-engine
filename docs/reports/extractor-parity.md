---
created: 2026-12-07
type: audit
status: complete
tags: [absa, extractor, parity]
---

# Extractor parity: Python port vs the Java jar

Lines compared: 1000 of 43539 (random sample, seed 2019)
Run time: 1480 s

| Measure | Value |
|---|---|
| Lines matching exactly, same order | 45.6% (456) |
| Lines matching exactly, any order | 45.7% (457) |
| Pair precision (port pairs the jar also gave) | 71.3% (2590 of 3634) |
| Pair recall (jar pairs the port also gave) | 72.4% (2590 of 3577) |

## The 50 worst lines

Misses = jar pairs the port lacks + port pairs the jar lacks.

### Line 22138 (32 misses)

Text: Friendly courteous and helpful staff at reception, notably Bert and Daphne, Although not in Amsterdam, Central the hotel, is only a 5min walk to the Amsterdam Sloterdijk station, which is a 5min train. Ride, away from Central 5min, walk to Spar, a nice supermarket Excellent food at the hotel. Bistro, thanks to the talented and passionate Chef Khalid, Be sure he's around and you'll be guaranteed a delicious experience. Our dinner there was truly sumptuous, Nice, cosy, modern, but warm decor Love the blue, porcelain touches and wood, And they had English news channels. If you need bedroom slippers, you need to ask at reception Free flow coffee, tea at all hours, at the very cosy hotel lounge. Our first 6 night stay was in a smallish room, but on our returning 1 night stay after a week, they gave us a much bigger room which was really spacious, Wish. It were the other way around, as it made more sense. Spending 6 nights in a more comfortably bigger room. 

- jar only: [('around way', 'it'), ('blue', 'porcelain touch'), ('excellent', 'supermarket food'), ('first', 'stay'), ('min', 'train'), ('min', 'walk'), ('nice', 'supermarket food'), ('night', 'stay'), ('only walk', 'amsterdam'), ('passionate', 'chef khalid'), ('room', 'stay'), ('stay', 'we'), ('sure', 'bistro'), ('talented', 'chef khalid'), ('warm', 'decor love')]
- port only: [('around', 'it'), ('blue', 'decor'), ('central', 'hotel'), ('central', 'minute'), ('excellent', 'food'), ('first', 'night stay'), ('free', 'flow'), ('nice', 'supermarket'), ('passionate', 'chef'), ('returning', 'night'), ('room', 'night stay'), ('talented', 'chef'), ('touches', 'decor'), ('truly sumptuous', 'dinner'), ('truly sumptuous', 'there'), ('warm', 'decor'), ('wood', 'decor')]

### Line 17749 (26 misses)

Text: Very courteous, helpful staff, Our special thanks to the lady who checked us in I couldn't get her name and Menno Concierge. The day we checked in my wife lost her handbag in Zaanse Schans. It had her IDs other valuables. We went to the police, but they were not of much help as it was not a criminal case. We arrived late at the hotel, tired stressed The lady at the check in greeted us with a big smile, gave us a few suggestions with regards to finding the handbag. She said she will leave a message with Menno to inquire with Lost Found at Zaanse Schans in the morning. Looking at us all stressed tired. She waived the parking charges for that night, which I had requested prior to my arrival In the morning, Menno made a few phone calls, including one of his friends living nearby Zaanse Schans, to see if she can be of any help When he called Zaanse Schans Info Centre when they opened, they informed that a handbag was brought in this morning by the parking guy, Its description, matched with my wife's Alhamdulillah. We were extremely delighted. Relieved We drove back there collected the handbag. Our trust in humanity got restored Check out was easy. We requested to leave our luggage for a few hours. The lady checked in our 7 pcs luggage without a frown, Menno, helped us in booking our airport cab loading our luggage into it. It was these kind gestures of the excellent staff of this hotel. That added to our delight, we left Amsterdam with good memories Location, Although it may seem a bit outside the city centre. It is within easy reach, 12, 15 min via trams, 7 9, which stops stone, throw away from the hotel. There are many shops, restaurants nearby as well Rooms. Superior rooms were spacious for two Beds were comfortable. Ensuites were clean, 

- jar only: [('bit', 'it'), ('description', 'they'), ('good', 'memory'), ('greeted', 'we'), ('nearby', 'zaanse schans'), ('not concierge', 'thanks'), ('spacious', 'superior room'), ('stone', '12'), ('stone', '7 9'), ('stressed', 'lady'), ('there collected', 'we'), ('tired', 'stressed')]
- port only: [('comfortable', 'bed'), ('good', 'memory location'), ('handbag', 'day'), ('handbag', 'we'), ('kind', 'gesture'), ('luggage', 'lady'), ('not menno', 'thanks'), ('spacious', 'room'), ('stone', 'which'), ('suggestions', 'lady'), ('superior', 'room'), ('us', 'lady'), ('us', 'menno'), ('valuables', 'it')]

### Line 26221 (24 misses)

Text: This was an email that I sent to their operations manager when he asked what they could improve on As per your request. Here is a list of the specifics of what your hotel could do to meet the minimum global standards of customer service. 1. Train your staff to welcome guests every time they walk into the hotel. I stayed at your hotel for a week and I was NEVER greeted with a hello good morning. Bon jour or anything else, 2 Train your staff to smile. There is nothing more universal than the power of it. Your staff is rude when approached to the point that I wonder if they chose the right career, hospitality, industry or if they really enjoy their job, They felt bothered and inconvenienced. When asked a simple question, You cannot train your employees to ask guests if they have any questions then get upset when they do 3. When I called the front desk for recommendations for restaurants in the vicinity of the Moulin Rouge, they said that they would have to call me back. However, they never did 4 Train your staff to not knock on guests room door to check on the mini bar when you are naked in the room. Taking a nap do this when guests are not in the room, Above all, do not open the door and disturb your guests. Sleep 5 Teach your staff, the difference. Between a birthday and an anniversary, I received a birthday card as opposed to a happy anniversary card. Once again, your staff knocked on my room door to deliver an incorrect celebratory card. While I was taking a nap, You can also improve their English language, comprehension, skills 6, Train your maintenance staff that there is nothing wrong with giving guests ONE extra coffee pod when asked per person staying in the room After spending a week at your hotel. The value of ONE additional coffee pod is insignificant. Less than 1 Euro, maybe 

- jar only: [('deliver', 'staff'), ('difference', 'sleep'), ('else', 'anything'), ('good', 'morning'), ('meet', 'hotel'), ('mini', 'bar'), ('never greeted', 'i'), ('not ask', 'you'), ('not train', 'they'), ('point', 'i'), ('really enjoy', 'they'), ('staff', 'sleep'), ('then upset', 'question'), ('what', 'hotel'), ('what', 'they')]
- port only: [('bothered', 'they'), ('comprehension', 'you'), ('good', 'hello morning'), ('here', 'list'), ('inconvenienced', 'they'), ('not staff', '4'), ('questions', 'they'), ('skills', 'you'), ('staff', 'you')]

### Line 24490 (22 misses)

Text: A GREAT HOTEL MAKES FOR A GREAT START TO YOUR DAY Check in time, even with 3. Other people in the lobby was a painless 7 minutes carried our bags to the room called the room. Shortly after we arrived in case, we had any questions. Good WiFi very few places can say that in London, newly remodeled, quick and HUGE elevator compared to all others in Europe, immaculate bathroom Android phone, so helpful used it every day. Comfy beds slept with the window open in April room better than expected very smart use of the space closet with shelves and hanging space. Free water and snacks opened the front door for us every time. Fresh flowers at reception, 4 minute walk to Paddington Station, charming, neighborhood, great Indian restaurant, one block away easy in house breakfast held our luggage on the last day. While we got in some more sightseeing and ALL the staff is genuine, helpful, professional and friendly. It makes a difference to walk through the lobby and have everyone eager to serve you, and they manage to do it without being fake or overbearing. This was my second trip to London. This will be where I stay next time for sure. 

- jar only: [('better', 'room'), ('difference', 'it'), ('door', 'free water'), ('hanging', 'space'), ('immaculate', 'bathroom phone'), ('minutes', 'people'), ('other', 'people'), ('serve', 'everyone'), ('that', 'place'), ('your', 'day')]
- port only: [('away easy', 'block'), ('bags', 'minute'), ('bags', 'person'), ('better', 'april room'), ('door', 'water'), ('eager', 'everyone'), ('free', 'water'), ('genuine', 'staff'), ('immaculate', 'android phone'), ('newly remodeled', 'elevator'), ('other', 'person'), ('where', 'this')]

### Line 18487 (21 misses)

Text: Check in was hard job as room wasn't ready. Lady at reception wasn't very professional in apologising for Situation, Although second receptionist carloine was more courteous, gave us vouchers for drinks. While we were waiting, Room aren't spacious when you've sofa bed being used as well. We were on 25th floor facing river siene. The view was just breathtaking: Room have got huge flat screen TV with multiple channels, including English Beds, were possibly the most comfortable. I have ever slept on in a hotel. Strangely, toilet was separate to main bathroom Tea. Coffee making facilities are available in room; It has very good working wifi signals free of cost. You also have safety locker in room as well. Breakfast had good variety, although you may have to queue to get into breakfast area. If it's busy Swimming pool is of decent size along with gym, It's 10 minutes walk to Eiffel tower as well to nearest metro station. If you are visiting Effiel, this is the place to be ask for river facing room 

- jar only: [('available', 'coffee'), ('flat', 'screen tv'), ('free', 'wifus signal'), ('job', 'check'), ('minutes', 'it'), ('pool', 'it'), ('possibly most comfortable', 'room'), ('very good', 'wifus signal'), ('working', 'wifus signal')]
- port only: [('as used', 'you'), ('available', 'making facility'), ('english', 'bed'), ('facing', 'room'), ('flat', 'screen'), ('free', 'wifi signal'), ('not ready', 'room'), ('size', 'swimming pool'), ('very good', 'wifi signal'), ('walk', 'it'), ('when used', 'sofa bed'), ('when used', 'you')]

### Line 32385 (20 misses)

Text: The room was very small. My request before booking was not even acknowledged. The air con unit was broken, which made it an uncomfortable temperature. At night, The bed was a little bit bigger, then a single which, for a couple, made sleeping, very difficult Wifi, kept disconnecting with low connectivity message continually popping up. Lastly, I was charged 75 for damage to an iron and throw I did not use the iron and not to sure how the throw got damaged from sitting on it. They have sent me pictures of the damage which is irrelevant as it was not caused by my stay. The lady who I spoke to regarding the charge said that they have several people who check the room before the guest stay. To ensure all is in good working order. I mentioned to her. If this is the case, why was the air con not working? The On button was clearly broken and can visually see it Her response? Wa? Did you report it? Her answer contradicts the several services checks. They apparently do before a room is occupied by the guest. I am currently waiting on a response from Mr Greg Black, the General Manager, which I should receive on 10 4. 17. In regards to refunding me, the 75, which I have been charged for damage, which has not been caused by my stay. 

- jar only: [('black', 'i'), ('clearly broken', 'the'), ('good', 'order'), ('low', 'connectivity message'), ('room', 'people'), ('several', 'people'), ('then single', 'bed'), ('wifi', 'single'), ('working', 'order')]
- port only: [('clearly broken', 'button'), ('disconnecting', 'which'), ('general', 'manager'), ('good', 'working order'), ('greg', 'i'), ('it', 'which'), ('low', 'connectivity'), ('not even acknowledged', 'booking'), ('not iron', 'i'), ('room', 'person'), ('several', 'person')]

### Line 5612 (19 misses)

Text: We absolutely loved this boutique hotel. The location is fantastic, especially for first time visitors to Amsterdam. It is close to Amsterdam Central Station and has trams directly out the front which are frequent and easy to use. The staff are friendly and went our of their way to make our stay unforgettable Special mention to Guest Service Manager, who made my son's birthday holiday. So wonderful, Our twin room was small but comfortable. The bed and pillows were amazing and it was very clean. We loved our view of the Amsterdam rooftops and listening to the church bells ring. Breakfast was good plenty of choice and a lovely environment, although a little expensive but standard price for a good hotel. We would highly recommend this hotel and would stay there again in a heart, beat 

- jar only: [('expensive', 'price'), ('first', 'time visitor'), ('frequent', 'front'), ('holiday', 'guest manager'), ('little', 'price'), ('small', 'room'), ('special', 'stay mention'), ('station', 'it'), ('twin', 'room'), ('unforgettable', 'stay mention')]
- port only: [('central', 'amsterdam station'), ('close', 'it'), ('first', 'time'), ('frequent', 'tram'), ('holiday', 'service manager'), ('little expensive', 'price'), ('small', 'twin room'), ('special', 'mention'), ('unforgettable', 'mention')]

### Line 4338 (18 misses)

Text: This was my first time in a CitizenM and it has been great. It starts with a really nice selfservice check in and even then, staff is hovering around to assist you A very nice polite, but not distant staff from the first beginning. Until the end, The room is amazing, a great bed, a really well functioning rain, shower with a massage handset mood, lightning controlled by the room iPad that also controls the tv set, the blinds and curtains. What not Complementary films to watch and a 24 7 food offering on the ground floor What's more to say! Yes, they offer a fine breakfast, but extra special is the bar on the 7th floor with a round walking balcony and an astonishing view on the Tower of London. You really shouldn't miss that. So all and all I now know my new favorite hangout in London, 

- jar only: [('assist', 'staff'), ('bed', 'room'), ('distant', 'staff'), ('not complementary', 'film'), ('really nice', 'selfservice check'), ('say', 'food offering'), ('very nice', 'polite'), ('walking', 'balcony')]
- port only: [('blinds', 'room ipad'), ('complementary', 'film'), ('more', 'film'), ('more', 'what'), ('more', 'what'), ('not distant', 'staff'), ('polite', 'staff'), ('really nice', 'selfservice'), ('round', 'walking balcony'), ('very nice', 'staff')]

### Line 5628 (17 misses)

Text: Great location right in the heart of the shopping district and close to all the main tourist locations Staff, very professional, smart and friendly, Very smart, contemporary interior design within an elegant, traditional building bathrooms very nice back of hotel, very, very quiet which is good nice little balcony. To many rooms and doors allow ventilation 

- jar only: [('balcony', 'which'), ('contemporary', 'design'), ('friendly', 'great right'), ('interior', 'design'), ('main', 'tourist staff'), ('smart', 'great right'), ('very professional', 'great right'), ('very smart', 'great right'), ('very very quiet', 'great right')]
- port only: [('balcony', 'quiet'), ('contemporary', 'interior design'), ('friendly', 'location staff'), ('great', 'location'), ('main', 'tourist location'), ('smart', 'location staff'), ('very professional', 'location staff'), ('very smart', 'interior design')]

### Line 39621 (16 misses)

Text: The breakfast was not the greatest, It was adequate, but not nearly as good as the the previous two hotels. We stayed at More fresh fruit instead of canned would be an improvement. Also scrambled eggs were watery and tasted powdered Boiled eggs were a better choice, but it would have been better to have them soft or medium boiled instead of hard boiled. Coffee was excellent, however, 

- jar only: [('also scrambled', 'egg'), ('choice', 'boiled egg'), ('have', 'it'), ('medium', 'they'), ('not better', 'it'), ('powdered', 'boiled egg'), ('soft', 'they'), ('tasted', 'boiled egg'), ('watery', 'egg')]
- port only: [('also watery', 'egg'), ('boiled', 'egg'), ('choice', 'egg'), ('improvement', 'we'), ('not better', 'egg'), ('powdered', 'egg'), ('scrambled', 'egg')]

### Line 1014 (14 misses)

Text: The shower was the best I've ever experienced in a hotel, superb water pressure and temperature High quality towels Very minimal counter space. In bathroom, though, Although the hotel boasts about it's beds, I was not overly impressed with ours Good, but not great, Overall experience very good. Very nice cafes in Shepherd Market area, which is only a few blocks away. 

- jar only: [('beds', 'it'), ('counter', 'space'), ('good', 'experience'), ('great', 'experience'), ('high', 'temperature towel'), ('minimal', 'space'), ('only away blocks', 'cafe'), ('superb', 'hotel pressure')]
- port only: [('about beds', 'it'), ('high', 'quality'), ('only away', 'market area'), ('overall', 'experience'), ('superb', 'water pressure'), ('very minimal', 'counter space')]

### Line 8417 (14 misses)

Text: Easy to metro, The staff was very kind Everything that you need just ask. They are so helpful. The hotel was designed very well so many fancy thing that you will find inside the hotel Neat Big space room Lobby was good. Instagramable Will be back and stay again. 

- jar only: [('everything', 'easy'), ('everything', 'staff'), ('everything', 'you'), ('good', 'thing'), ('so many', 'thing'), ('very kind', 'everything')]
- port only: [('back', 'instagramable'), ('big', 'space room'), ('just ask', 'you'), ('many', 'thing'), ('neat', 'space room'), ('so good', 'lobby'), ('so good', 'thing'), ('very kind', 'staff')]

### Line 2194 (12 misses)

Text: Concierge was extremely helpful and full of positive energy. Tony and his colleague helped collect a box, so I could FedEx items back to the. U S. All I had to do was pack and provide my account number and address. Thank YOU. They were also extremely knowledgeable of the city and surrounding areas Provided excellent. The concierge provided excellent transportation directions to various areas. Again, THANKS Front desk was aware of my arrival from the another country and had a room available for me to check in upon my arrival from Manchester. The gal at the front desk was very hospitable, beautiful smile and suggested a great place for a traditional English breakfast. All the staff I met are keepers 

- jar only: [('address', 'u all'), ('again aware', 'thanks desk'), ('number', 'u all'), ('pack', 'u all'), ('room', 'thanks desk')]
- port only: [('aware', 'desk'), ('collect', 'colleague'), ('collect', 'tony'), ('front', 'desk'), ('number', 'u'), ('pack', 'u'), ('room', 'desk')]

### Line 6450 (12 misses)

Text: Kempinski, Hotel, perfect and exceptional, even compared to 5 star hotels in European capitals, Check in was early and fast. We upgraded to Junior Suite. The suite is spacious and comfortable. The furnishings are luxurious and stylish. The suite is equipped with a tablet with references to restaurants and attractions. The luxurious bathroom features a spacious bathtub and an extraordinary waterfall shower. The taps are activated by touching a digital button, So is the temperature of the water Breakfast is exceptional in quality and selection. You can order French toast, pancake dim sum. The attitude of the staff is great. Everyone smiles courteously. I asked the receptionist to help me solve a personal problem unrelated to Kempinski. Although this is not his job, he helped me and professionally solved the problem. There was no problem at the hotel itself. It all worked out. The lobby is wonderful. We sat for one evening drinking excellent cocktails which we had received from the hotel. Even when we arrived, a delicious cake was sent to the room as a gesture of welcome The hotel is in a pleasant environment On a short walk. You can reach the Parliament, the Museum Quarter or the pedestrian area of Stephan's Church. You can also travel in Tram on line 1 to the Museum Island and on line 2 back along the beautiful Ringstrasse 

- jar only: [('early', 'check'), ('excellent', 'evening cocktail'), ('exceptional', 'temperature'), ('problem', 'i'), ('receptionist', 'i'), ('welcome', 'hotel')]
- port only: [('dim', 'pancake sum'), ('environment', 'hotel'), ('excellent', 'cocktail'), ('junior', 'suite'), ('so exceptional', 'temperature'), ('sum', 'you')]

### Line 13795 (12 misses)

Text: If what was booked as described as a superior double, was actually this room, I fear for those that might occupy the standard room. This was a fairly sub standard room by any objective measure, Quite small on two levels: generally standard Premier, inn, Travelodge, decor equipment, etc. But in the basement so generally noisy and quite airless Foyer area is very cramped, particularly when coach parties arrive, as seems to be the norm for this hotel. Restaurant dining room, also very cramped, Not a place to linger. Unless you are, of course, waiting to see reception when the coachees arrive, 

- jar only: [('also very cramped', 'restaurant room'), ('fairly sub', 'room'), ('generally so noisy', 'foyer area'), ('generally standard', 'premier'), ('quite', 'measure'), ('quite airless', 'foyer area'), ('room', 'those')]
- port only: [('fairly sub', 'standard'), ('quite airless', 'basement'), ('room', 'that'), ('so generally noisy', 'basement'), ('standard', 'premier')]

### Line 1840 (11 misses)

Text: The hotel was really really awesome, like 4 5 stars everywhere, clean and tidy all furniture is new and modern staff, very friendly wifi top level. I will book in the future. Again Everything was perfect. 

- jar only: [('clean', 'furniture'), ('new', 'furniture'), ('really really awesome', 'hotel'), ('tidy', 'furniture'), ('top', 'wifus level'), ('very friendly', 'wifus level')]
- port only: [('new', 'staff'), ('really really everywhere awesome', 'hotel'), ('staff', 'furniture'), ('top', 'wifi level'), ('very friendly', 'wifi level')]

### Line 5072 (11 misses)

Text: I would look no further for my next time. Everything is top. The room was a bit cold because they switched to spring settings, but the staff is super friendly, smiling, ready to make things work. The bed is comfy, the wifi is one of the fastest. I have seen in a hotel, It is just cumbersome to login every time but honestly no complaint compared to the other hotels with terrible wifi. 

- jar only: [('friendly', 'staff'), ('just cumbersome', 'it'), ('login', 'it'), ('not further', 'i'), ('spring', 'they'), ('super', 'friendly'), ('terrible', 'wifus')]
- port only: [('make', 'staff'), ('no further', 'i'), ('super friendly', 'staff'), ('terrible', 'wifi')]

### Line 5720 (11 misses)

Text: Reception, Marina Panic was working at our arrival, was very, very helpful and fast in check in check out They provided us all needed info booked restaurant in general. It was very nice to communicate. Hotel is good located, The room was ok. Comfortable clean beds are wider than I even expected. Bathroom is clean and spacious enough Slippers weren't in the room at our arrival, but I asked the reception and were provided at once Coffee tea, bathrobes nice view from the window Generally. Hotel is clean enough. 

- jar only: [('booked', 'info restaurant'), ('communicate', 'it'), ('enough', 'slipper'), ('good located', 'hotel'), ('needed', 'info restaurant'), ('not room', 'slipper'), ('spacious', 'slipper')]
- port only: [('booked', 'restaurant'), ('needed', 'restaurant'), ('not enough room', 'slipper'), ('restaurant', 'they')]

### Line 19045 (11 misses)

Text: Le Parisis Hotel is a beautiful hotel, located in quite a central location, Very close to the metro station, only 10 minutes from the Eiffel Tower and heaps of restaurants surrounding it. It'S not too far from the Arc de Triomphe or the Champs Elysees about a 30 minute. Walk but it takes you through some beautiful views of Paris. If safety is a concern, we felt very safe in the area. We walked to the Eiffel Tower around midnight and came back around 2 30, but the area was still very lively. With lots of people walking around The staff are extremely friendly accomodating. We were always greeted with a smile and always asked about our day and what we planned to do for the day. We were allowed to check in at 12 because our room was ready at no extra cost, which was a very nice touch, considering we'd been in Paris since 9am. All in all, it was an amazing stay and I would definitely recommend it. Stay there again. 

- jar only: [('always asked', 'we'), ('considering', 'room'), ('de', 'arc triomphe'), ('located', 'hotel'), ('too triomphe', 'it'), ('touch', 'cost'), ('what', 'we')]
- port only: [('extremely friendly', 'staff'), ('not too far', 'it'), ('not touch', 'cost'), ('very close', 'hotel')]

### Line 19868 (11 misses)

Text: Very well located hotel, 5min, walking from Probenou Metro Station, yellow line and the Barcelona's Convention Center BCC is 10min within walking distance In front of the BCC. There is a Beira Mar Mall, where one can find out a huge supermarket with nice prices. The beach is also a great point that is suitable for swimming Other activities. Nearby are bike, three blocks away: a rent bike agency charges, 15 24h e bike; restaurants, drugstore, open top tourist bus and so on. The Hotel has a great breakfast that costs 18 90, though at the next corner there is a cafe croissant coffee, 2 2. The Hotel per se has a well cleaned and modern room Gracias, a todos los catalanes por su generosidad'y la rica, acogida 

- jar only: [('90', 'breakfast'), ('away bike', 'nearby'), ('gracias', 'hotel'), ('modern', 'room gracias'), ('well cleaned', 'room gracias')]
- port only: [('18', 'breakfast'), ('min', 'bcc'), ('min', 'walking'), ('modern', 'room'), ('room', 'hotel'), ('well cleaned', 'room')]

### Line 27043 (11 misses)

Text: Not conveniently located from the airport or in to central Paris, It is eother 20. In a taxi to central Paris or a 90 min walk. The room was unbelievably small and It comfortable for three people in the family room. I paid 150 for one night for a family room, but it was not comfortable, no small luxuries and not ideally located The fire. Alarm went off early in the morning which disrupted the breakfast routine. We were dragged out of the hotel very early, because a chef burnt some toast and set the alarm off From then on. There was insufficient breakfast on the counter and it took us nearly an hour of waiting for toast and eggs to arrive. Overall, I was very disappointed with the hotel. Please don't stay here. 

- jar only: [('20', 'it'), ('comfortable', 'it'), ('eother', 'it'), ('min', 'walk'), ('routine', 'which'), ('us', 'it'), ('very overall disappointed', 'i')]
- port only: [('eother 20', 'it'), ('nearly hour', 'breakfast'), ('overall very disappointed', 'i'), ('routine', 'morning')]

### Line 32929 (11 misses)

Text: The cooked buffet breakfast was disappointing and not worth the money, Cold bacon, not very nice, hash, browns and burnt sausages that were lukewarm and generally unappetising. The bread rolls and the muffins were nice, though 

- jar only: [('burnt', 'sausages'), ('lukewarm', 'brown'), ('lukewarm', 'hash'), ('lukewarm', 'nice'), ('lukewarm', 'sausages'), ('nice', 'bread roll')]
- port only: [('burnt', 'sausage'), ('cold', 'bacon'), ('lukewarm', 'sausage'), ('not money', 'buffet breakfast'), ('not very nice', 'bacon')]

### Line 42565 (11 misses)

Text: Depending on which staff you spoke to at breakfast, some staff were not very good at communicating, not responsive to customers needs breakfast tables, had missing, saucers cutlery, etc. This let the whole experience down, but on the plus side, then you got staff who were extremely helpful and went the extra mile Bit too cold in the area by bar nearest the front door. 

- jar only: [('down experience', 'this'), ('extra', 'mile bit'), ('missing', 'saucer cutlery'), ('not had', 'staff'), ('side', 'this'), ('tables', 'responsive'), ('too cold', 'staff')]
- port only: [('bit', 'you'), ('experience', 'this'), ('extra', 'mile'), ('too cold', 'you')]

### Line 4125 (10 misses)

Text: We were traveling with our family who have a baby. Everything was supplied, cot, bedding, etc, and he even got his own little welcome pack, which was a lovely little touch. Reception, were very accommodating and had our rooms ready. Even though we arrived early, they let us check in Very high quality extras in room. Huge television, beautiful, crystal glasses, comfy bedding, An enjoyable stay, 

- jar only: [('beautiful', 'television'), ('crystal', 'glass'), ('very high', 'quality extra')]
- port only: [('check', 'they'), ('crystal', 'glasses'), ('ready', 'reception'), ('rooms', 'reception'), ('us', 'they'), ('very accommodating', 'reception'), ('very high', 'quality')]

### Line 5415 (10 misses)

Text: Single room had a double bed and was very spacious. It was the same room I had before When I got back to my room after the first afternoon, there was complimentary fruit waiting for me, which was very nice. The staff were friendly and helpful. The bed was comfortable and room, spacious and ensuite facilities were very clean. The tube was close by and location was central to attractions. I wished to visit 

- jar only: [('close central', 'tube'), ('very clean', 'ensuite facility'), ('very nice', 'which')]
- port only: [('central', 'location'), ('close', 'tube'), ('very clean', 'ensuite'), ('very clean', 'facility'), ('very clean', 'room'), ('very clean', 'spacious'), ('very nice', 'fruit')]

### Line 8678 (10 misses)

Text: The bed was very comfortable. The room was a nice size, tastefully decorated in a modern french country design, Amazing support, beams artfully refinished throughout the whole structure Is both comfortable and artsy. The staff are exceedingly helpful and friendly. They take the time out for you to make reservations, help you find facilities and anything else. Your heart desires. The location is amazing, You just walk out the door and there are amazing restaurants, wonderful boutiques, small grocery, fresh fruit markets, pharmacy and anything else that you might want An 8 minute walk to the front of Notre Dame Cathedral. Staying on Ile, St Louis was very pleasant. Experience and this hotel is outstanding. I will stay at this hotel. My next trip to Paris 

- jar only: [('anything', 'you'), ('artsy', 'beam'), ('comfortable', 'beam'), ('else', 'anything'), ('else facilities', 'you'), ('very pleasant', 'st louis')]
- port only: [('else anything', 'you'), ('find', 'they'), ('very pleasant', 'louis'), ('you', 'they')]

### Line 12617 (10 misses)

Text: Breakfast for italian people, Italian people take one espresso, coffe and croissant with cream 

- jar only: [('coffe', 'people'), ('croissant', 'people'), ('espresso', 'people'), ('italian', 'people'), ('italian', 'people')]
- port only: [('coffe', 'person'), ('croissant', 'person'), ('espresso', 'person'), ('italian', 'person'), ('italian', 'person')]

### Line 12957 (10 misses)

Text: Noise from outside our bedroom window, We were in Room 18, first floor room at rear of hotel, Although there was no noise from other guests adjacent rooms in the hotel. We were kept awake at night by a loud electrical hum from somewhere at the rear of the building. We could not establish where it was coming from, but it kicked in at about 10 15pm and then on and off throughout the night. It sounded like a compressor on a refrigeration unit Very, very loud intrusive and resulted in very little sleep on Friday, Saturday nights. It was so bad. We decide to end our trip return home a day early. We did ask on Friday night. If there was another room we could relocate too but were told there was nothing available. 

- jar only: [('awake kept', 'we'), ('first', 'floor room'), ('intrusive', 'it'), ('outside', 'bedroom window'), ('resulted', 'it'), ('very loud', 'intrusive')]
- port only: [('available', 'nothing'), ('first', 'floor'), ('not where', 'we'), ('very loud intrusive', 'refrigeration unit')]

### Line 15538 (10 misses)

Text: Breakfast, If there is anything that they can really improve, it would be this. The food served was ok, but it gets really boring if you are staying for more than 5 days as it is the same thing every single day, It is inconsistent, perhaps 6 12 times I had breakfast, they ran out of cutlery, cups, etc, and I had to Ask someone before they brought new clean ones out. The servers were mostly grumpy and unpleasant. Some of them were ok, but most of the staff there made us feel like they'd, rather not have us there. Sometimes the person in charge of greeting guests as they come in, do not even greet us or say hi, which I find very strange. 

- jar only: [('hi', 'i'), ('not us', 'they'), ('ok', 'they')]
- port only: [('feel', 'most'), ('hi', 'person'), ('not us', 'person'), ('ok', 'food'), ('ok', 'some'), ('us', 'most'), ('which', 'i')]

### Line 16825 (10 misses)

Text: The Cleanliness issue has a big question mark the 5 stars. Hotels needs to invest more on the cleanliness issue. In one day they didn't clean our room at all. We asked them on the middle of the day and we left the room. Then we return back by night and nothing happened. I requested an upgrade over the phone before i arrive, but this is not happen and the employee who talked to me over the phione forget to add it to the booking it self. The fromt office employee said that to me, 

- jar only: [('big', 'question mark'), ('more invest', 'hotels'), ('not happen', 'this'), ('that', 'fromt employee'), ('them', 'we')]
- port only: [('big', 'question'), ('fromt', 'office employee'), ('invest', 'hotel'), ('question', 'cleanliness issue'), ('that', 'office employee')]

### Line 22171 (10 misses)

Text: Very friendly, helpful front desk staff always going the extra mile is assisting us where they could views from the 6th floor was lovely as La Sagrada in site and room clean comfy too, with great views to the city, vibes, easy access to tourist attractions and local facilities. Safe environment, great for families, 

- jar only: [('clean', 'comfy'), ('great', 'safe environment'), ('helpful', 'front staff'), ('us', 'front staff'), ('very friendly', 'front staff')]
- port only: [('clean', 'room'), ('front', 'desk'), ('helpful', 'desk staff'), ('safe', 'environment'), ('us', 'desk staff')]

### Line 22809 (10 misses)

Text: Lovely staff, Crisp white sheets on a comfy bed and everything we needed in the bathroom loved the Crabtree Evelyn toiletries Breakfast was very good: lots of choice, hot cooked food too, and no soggy toast in sight, Delicious croissants and pastries, and an excellent bread selection too. To top it all the view over London from the Sky lounge is fantastic. 

- jar only: [('breakfast', 'crisp sheet'), ('breakfast', 'everything'), ('breakfast', 'staff'), ('fantastic', 'view'), ('white', 'crisp sheet')]
- port only: [('crisp', 'sheet'), ('delicious', 'croissant'), ('toiletries', 'everything'), ('very good', 'breakfast'), ('white', 'sheet')]

### Line 27009 (10 misses)

Text: On arrival, ladies on reception tried to authorised credit card, but beacuse of big ammount. It was unsucsesfully. I tried to explain to try 3 times on smaller ammount, but they told me to go to cash machine to get cash. It was additional cost for me as maximum. How much I can ger on cash machine per transaction was 250GBP till maximum ammount of 1200GBP, so I paid 5 x charges for geting cash 90EUR. When I came to reception with cash, there was 400GBP more to be paid and, as I couldn't get any more cash, I asked again to try with credit card, and this time it was sucessfully. If they were listen to me from begining, I could avoid additional charges for geting cash. Big minus beacuse of this 

- jar only: [('5', 'i'), ('authorised', 'credit card'), ('big', 'ammount'), ('me', 'they'), ('smaller', 'ammount')]
- port only: [('250gbp', 'much'), ('authorised', 'lady'), ('big', 'amount'), ('maximum', 'amount'), ('smaller', 'amount')]

### Line 30240 (10 misses)

Text: Bar breakfast staff was a bit miserable and made the atmosphere. Less. Relaxing Single room lacked ambience, quite spartan Comfy, but basic 

- jar only: [('ambience', 'room'), ('atmosphere', 'bar staff'), ('basic', 'room'), ('comfy', 'room'), ('miserable', 'bar staff'), ('quite spartan', 'comfy'), ('relaxing', 'room')]
- port only: [('atmosphere', 'breakfast staff'), ('miserable', 'breakfast staff'), ('spartan', 'comfy')]

### Line 41038 (10 misses)

Text: Thought the safety deposit box held at reception a bit expensive, especially if you are staying more than a few days, really missed, not having a safe in the room Bit disappointed with the location of our room. 201 window was opaqued as looked onto the marble. Stair well had to ask for it to be opened closed noises at night if left open as sound travels up the marble stair way when people are coming in in very jolly moods, Room could have done with a main light, as it was a bit dim with Just the small bedside wall lights so not having an outside window made this worse. 

- jar only: [('dim bit', 'it'), ('more', 'you'), ('small', 'bedside light'), ('sound', 'travels'), ('worse', 'window')]
- port only: [('dim', 'it'), ('marble', 'stair way'), ('not disappointed', 'you'), ('not safe', 'you'), ('small', 'wall light')]

### Line 5873 (9 misses)

Text: Location is amazing for Sherlock Homes, museum, Madame Tussaud's and tube station at end of the street. Lots of places to eat and shops within a minutes of hotel Hotel is beautiful and staff friendly and helpful. We went for my daughter, 18th and hotel staff had left a beautiful birthday card and cake on arrival in our room Would recommend this hotel 

- jar only: [('18th', 'staff'), ('beautiful', 'place'), ('cake', 'staff'), ('card', 'staff'), ('hotel', 'staff')]
- port only: [('18th', 'hotel staff'), ('beautiful', 'lot'), ('cake', 'hotel staff'), ('card', 'hotel staff')]

### Line 9090 (9 misses)

Text: Very clean The Roof terrace is fantastic: Nice light room on the tenth floor with floor to ceiling windows and view of the city, Trams, almost at the front door and train and metro station. A very short walk. Cafe, prices reasonable Staff pleasant and offered good restaurant suggestion for Easter Sunday night and had the tv fixed same day. I reported a problem. 

- jar only: [('light', 'room'), ('nice', 'room'), ('pleasant', 'price staff'), ('reasonable', 'price staff'), ('very clean', 'roof terrace')]
- port only: [('nice', 'light room'), ('reasonable', 'staff'), ('suggestion', 'staff'), ('tenth', 'floor')]

### Line 17638 (9 misses)

Text: Very good hotel, Clean, pretty good location. It has car parking in the hotel with acceptable price in Amsterdam, 15Eur per day, Stuff very polite, and let us pass with bycicles through the hall 

- jar only: [('clean', 'hotel'), ('good', 'hotel')]
- port only: [('clean', 'location'), ('parking', 'it'), ('pass', 'it'), ('stuff', 'it'), ('us', 'it'), ('very good', 'hotel'), ('very polite', 'stuff')]

### Line 18596 (9 misses)

Text: Perfect location Staff was extremely polite and helpful. Nice decor Kitchen was great Great shower, with rain head and hand held sprayer Grocery store a block down the street Good restaurants around the corner. 

- jar only: [('extremely polite', 'perfect staff'), ('good', 'street restaurant'), ('held', 'sprayer store'), ('nice', 'decor kitchen')]
- port only: [('extremely polite', 'location staff'), ('good', 'restaurant'), ('held', 'grocery store'), ('nice', 'decor'), ('perfect', 'location')]

### Line 30574 (9 misses)

Text: Room was quite noisy, especially Monday. Am I paid for a triple room, but toiletries were only provided for two, and sometimes I even had to ask for those Also. Only two cups and milk portions were left daily. I arrived by taxi from the airport and paid approx. 24 euros on leaving staff asked. If I wanted a taxi, I said I would pick one up from the corner outside staff said they could call one for me. I asked if it would be the same price and they said yes, The driver started with 3 euros on his meter, rather than the 2 10, which is standard, and when we reached the airport he added 9 euros onto the meter price. This was an unpleasant ending. I had used other taxis during our stay and this was the only unpleasant experience. 

- jar only: [('ask', 'i'), ('euros', 'i'), ('only provided', 'toiletries'), ('said', 'i'), ('standard', '2 10'), ('standard', 'reach')]
- port only: [('also ask', 'i'), ('only provided', 'toiletry'), ('standard', '2')]

### Line 568 (8 misses)

Text: This hotel is in a great location: It's within close walking, distance of nice, restaurants, shopping museums and public transportation. The staff is professional, friendly and helped us with all of our needs. The lobby has a nice atmosphere with a bar and plenty of sofas to lounge in The AC worked great, which was such a relief from the July heat. I would stay here again in a heartbeat 

- jar only: [('great', 'atmosphere'), ('relief', 'which'), ('such', 'relief')]
- port only: [('atmosphere', 'lobby'), ('great', 'lobby'), ('museums', 'restaurant'), ('relief', 'atmosphere'), ('transportation', 'restaurant')]

### Line 1509 (8 misses)

Text: Great location, near good public transport connection Hotel is good and comfortable. Nothing special 

- jar only: [('good', 'great location'), ('good', 'transport hotel'), ('public', 'transport hotel')]
- port only: [('good', 'connection hotel'), ('good', 'connection hotel'), ('good', 'location'), ('great', 'location'), ('public', 'transport')]

### Line 5786 (8 misses)

Text: Everything Very good breakfast great bathroom, with amenities, Very clean Comfy room and bed Very goox area less than 5 from the subway 

- jar only: [('great', 'everything bathroom'), ('very clean', 'comfy room'), ('very good', 'everything bathroom'), ('very goox', 'bed area')]
- port only: [('comfy', 'room'), ('great', 'breakfast bathroom'), ('very clean', 'room'), ('very good', 'everything')]

### Line 6605 (8 misses)

Text: The hotel has a great vibe, the staff were extremely friendly. The room was exactly as detailed in the pictures would definetly go back. If I were to compare it to Marble Arch, I would say a little trendier and the staff here provided customer service. That was leaps and bounds ahead of Marble Arch. Thank you for the experience and hope to see you again soon. 

- jar only: [('compare', 'i'), ('exactly detailed', 'room'), ('little', 'trendier'), ('service', 'trendier')]
- port only: [('little', 'trendy'), ('marble', 'arch'), ('marble', 'arch'), ('trendier', 'i')]

### Line 15804 (8 misses)

Text: The en suite door was just a frosted glass divider that didn't lock or even fully seal a little awkward Kinda cold in the room at night. Fine once you're under the covers, but still I'm quite tall. So the sink was a little low for me. But that's just nitpicking: 

- jar only: [('awkward', 'kinda cold'), ('en', 'suite door'), ('little', 'kinda cold'), ('not cold', 'glass divider'), ('once covers', 'you')]
- port only: [('awkward', 'cold'), ('covers', 'you'), ('kinda cold', 'that')]

### Line 16499 (8 misses)

Text: As stated, we got upgraded to a suit, which I was stunning. The only draw back is that it faces the busy road at the front of the hotel, so traffic noise was quite bad at all times and the curtains did let a fair bit of light through. So the room was still fairly light in the middle of the night. Would def go back and stay again, but would request to stay in a room further into the hotel so not to be effected by the road 

- jar only: [('fairly still light', 'room'), ('only', 'draw back'), ('so quite bad', 'noise'), ('traffic', 'noise')]
- port only: [('faces', 'it'), ('only', 'draw'), ('so quite bad', 'traffic noise'), ('still fairly light', 'room')]

### Line 19422 (8 misses)

Text: Central location, lots of restaurants, nearby Loved the indoor pool Beds were comfy and nice touches like bathrobes. There is a taxi stand right in front of the hotel and the metro. Stop is nearby 

- jar only: [('indoor', 'pool bed'), ('nearby', 'stop')]
- port only: [('central', 'location'), ('comfy', 'location'), ('indoor', 'pool'), ('loved', 'pool bed'), ('nearby', 'love'), ('nice', 'touch')]

### Line 23100 (8 misses)

Text: The staff is fantastic in EVERY way. Their caring helpfulness and support was amazing. When I travel this far from home, it made me feel very safe and secure. 

- jar only: [('amazing', 'caring helpfulness'), ('secure', 'i'), ('this', 'i'), ('very safe', 'i')]
- port only: [('amazing', 'helpfulness'), ('caring', 'helpfulness'), ('feel', 'it'), ('me', 'it')]

### Line 39216 (8 misses)

Text: Bathroom lightning was quite dark. I e bathroom needs more lamps, Pillow was extra soft. You basically sleep on a mattress Five star hotel should be able to offer guests two different, pillows, soft and firm, so that they could choose which one they like more Minibar, should be equipped better, more still, water, more drinks to choose. 

- jar only: [('different', 'pillow'), ('extra soft', 'pillow'), ('firm', 'pillow'), ('water', 'they')]
- port only: [('different', 'guest'), ('extra', 'soft'), ('pillows', 'guest'), ('soft', 'guest')]

### Line 651 (7 misses)

Text: The bed was very comfy and lovely toiletries in the room. Nice historical building, The grill restaurant - was very nice. Although too expensive, Some of the staff were very nice, but are the exception not the norm? 

- jar only: [('lovely', 'toiletries'), ('very nice', 'building'), ('very nice', 'staff')]
- port only: [('exception', 'some'), ('lovely', 'toiletry'), ('very nice', 'grill restaurant'), ('very nice', 'some')]

