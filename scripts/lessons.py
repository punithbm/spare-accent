"""Writes src/data/lessons.json. CAPS parts are the stressed (big) syllables, "_" is a word gap.
male_word is [text, speed] where the male voice needs its own take.
say_word / say_line override pronunciation with misaki markup: [text](/phonemes/)."""
import json, os
R = [
("The soft T","water","WAH der","Between vowels, when the second is unstressed, an American T becomes a quick, light D. Tap the ridge behind your top teeth and move on.","Better get a bottle of water.",{}),
("The strong R","car","KARR","Always finish the R. Pull your tongue back without letting it touch the roof of your mouth, and hold the sound.","Park the car near the door.",{"male_word":["car,",1.0]}),
("V and W","very well","VEH ree _ WEL","For V, rest your top teeth on your lower lip and buzz. For W, round your lips and keep your teeth out of it.","We’ll visit the village on Wednesday.",{}),
("The two THs","think, this","THINK _ THIS","Put the tip of your tongue lightly between your teeth and let air flow. Add voice for “this”, only air for “think”.","I think this is the third one.",{"apart":True}),
("The puff of air","paper","PAY per","P, T and K get a small burst of air at the start of a stressed syllable. Hold your palm near your lips to feel it. After an S, as in “spy”, there is no puff.","Pay Tim ten dollars for the tickets.",{}),
("Moving stress","photographer","fuh TAH gruh fer","Stretch one syllable and rush the rest. In “photograph” the stress is on the first syllable; here it moves to the second.","The photographer took one photograph.",{}),
("Sentence rhythm","I’ll call you tomorrow","I’ll _ CALL _ yuh _ tuh MAR oh","Land on the words that carry meaning and let the small words shrink. This changes how you sound more than any single letter.","I’ll call you tomorrow about the meeting.",{"say_word":"I'll call [you](/jə/) [tomorrow](/təmˈɑɹO/)","say_line":"I'll call [you](/jə/) [tomorrow](/təmˈɑɹO/) about the meeting."}),
("Rich or reach","rich, reach","RICH _ REECH","For “rich”, relax your mouth and keep it quick. For “reach”, smile a little and hold the vowel longer.","It’s easy to reach the big kitchen.",{"apart":True}),
("The wide A","answer","AN ser","Drop your jaw and spread your lips, as in “cat”. Americans use this same sound in class, ask, last and half.","Ask the class after lunch.",{}),
("The open O","hot","HAHT","Open wide and leave your lips unrounded. It is close to the “ah” you say for a doctor.","Stop at the shop for a hot chocolate.",{}),
("The long O","home","HOHM","This vowel moves. Start with loose lips, then close them into a small circle as if you are about to whistle.","I won’t go home alone.",{}),
("The long A","late","LAYT","This vowel moves too. Start with “eh” and slide up towards “ee” before you close the word.","They came late on the same day.",{}),
("The lazy vowel","banana","buh NA nuh","Unstressed vowels often fade to a short, lazy “uh”. Only the middle of “banana” gets a full vowel.","I had a banana and a sandwich.",{}),
("The dark L","full","FULL","At the end of a word, pull the back of your tongue up and back as you make the L. It should sound deep, almost like “fuol”.","Call me when the hall is full.",{}),
("One sound: ER","work","WERK","Go straight to the R. There is no separate vowel before it, so hold “er” as one long sound.","The first nurse works on Thursday.",{}),
("The missing T","twenty","TWEN ee","After an N, Americans often drop the T in everyday speech. Go from the N straight to the next vowel.","I met twenty people at the center.",{"say_word":"[twenty](/twˈɛni/)","say_line":"I met [twenty](/twˈɛni/) people at the [center](/sˈɛnəɹ/)."}),
("The caught T","button","BUH tn","Catch the air in your throat for the T, then let the N out through your nose. There is no vowel before the N.","I’ve forgotten which button it was.",{"say_word":"[button](/bˈʌtᵊn/)"}),
("Starting with S","school","SKOOL","Begin on the S itself, like a small hiss. Do not add “ee” or “ih” before it.","The school is on a small street.",{}),
("The buzzing S","days","DAYZ","When you add an S after a vowel or a voiced sound, it buzzes like a Z. Touch your throat; it should keep vibrating.","He was busy for three days.",{}),
("The ED ending","worked","WERKT","After sounds like K, P and S, the ending is just a quick T. It does not add a syllable.","I worked, cooked and walked home.",{}),
("The soft ZH","usually","YOO zhoo uh lee","Make a “sh” and switch your voice on. The same sound sits in the middle of measure, vision and decision.","I usually measure it twice.",{"say_word":"[usually](/jˈuʒuəli/)","say_line":"I [usually](/jˈuʒuəli/) measure it twice."}),
("Z, not J","zero","ZEER oh","Keep your tongue tip close to the ridge without touching it, so the air never stops. For J, the air stops first, then bursts out.","The zip code has two zeros.",{}),
("Linking words","turn it off","TER ni DOFF","Join a final consonant to the next vowel so three words sound like one. The T in “it” becomes a soft D.","Pick it up and turn it off.",{"say_word":"[turn](/tˈɜɹn/) [it](/ɪT/) [off](/ˈɔf/)","say_line":"[Pick](/pˈɪk/) [it](/ɪT/) [up](/ˈʌp/) and [turn](/tˈɜɹn/) [it](/ɪT/) [off](/ˈɔf/)."}),
("Noun or verb","a record, to record","uh _ REH kerd _ tuh _ rih KORD","For the noun, stress the first part. For the verb, stress the second. Present, object and permit work the same way.","Record the song and break the record.",{"say_word":"a [record](/ɹˈɛkəɹd/), to [record](/ɹəkˈɔɹd/)","say_line":"[Record](/ɹəkˈɔɹd/) the song and break the [record](/ɹˈɛkəɹd/)."}),
("Paired nouns","credit card","KREH dit _ kard","When two nouns make one thing, you usually stress the first and let the second drop. Phone number and bus stop work the same way.","My credit card is in my backpack.",{"say_word":"[credit](/kɹˈɛdət/) [card](/kˌɑɹd/)","male_word":["[credit](/kɹˈɛdət/) [card](/kˌɑɹd/),",1.0],"say_line":"My [credit](/kɹˈɛdət/) [card](/kˌɑɹd/) is in my backpack."}),
("Vanishing syllables","comfortable","KUMF ter bul","It looks like four syllables, but most Americans say three. Every, chocolate and interesting shrink the same way.","Every chair here is comfortable.",{"say_word":"[comfortable](/kˈʌmftəɹbəl/)","say_line":"[Every](/ˈɛvɹi/) chair here is [comfortable](/kˈʌmftəɹbəl/)."}),
("Thirteen or thirty","thirteen, thirty","ther TEEN _ THER dee","Stress the end of “thirteen” and say a clear T. Stress the start of “thirty” and use the soft T from day one.","It’s thirty dollars, not thirteen.",{"say_word":"[thirteen](/θɜɹtˈin/), [thirty](/θˈɜɹTi/)","say_line":"It's [thirty](/θˈɜɹTi/) dollars, not [thirteen](/θɜɹtˈin/)."}),
("Gonna","going to","GUH nuh","In relaxed speech, “going to” before a verb shrinks to “gonna”. Say it this way, but write it in full.","I’m going to need a minute.",{"say_word":"[going to](/ɡˈʌnə/)","say_line":"I'm [going to](/ɡənə/) need a minute."}),
("Question tunes","Are you ready?","ar _ yuh _ REH dee","For a yes or no question, let your voice climb at the end. For where, what and why, let it fall.","Where are you going? Are you coming back?",{}),
("All together","better late than never","BEH der _ LAYT _ thun _ NEH ver","Soft T, long A, a tiny “than”, and a V with your teeth on your lip. Put the weight on the big parts.","I’d better go, or I’ll be late for work.",{}),
]
out=[]
for i,(name,word,parts,tip,line,x) in enumerate(R,1):
    ps=[]
    for p in parts.split():
        if p=="_": ps[-1]["gap"]=True
        else: ps.append({"t":p,"big":p.isupper() and p not in("I",)})
    out.append({"n":i,"name":name,"word":word,"parts":ps,"tip":tip,"line":line,**x})
f=os.path.join(os.path.dirname(__file__),"../src/data/lessons.json")
json.dump(out,open(f,"w"),ensure_ascii=False,indent=1)
print(len(out),"lessons")
