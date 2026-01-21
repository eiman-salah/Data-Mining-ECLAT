import pandas as pd
from itertools import combinations

min_sup = int(input("Enter minimum support value: "))
min_conf = float(input("Enter minimum confidence as decimal: "))

df = pd.read_excel("C:/Users/meme/Downloads/Horizontal_Format (1).xlsx")
df['items'] = df['items'].apply(lambda x: [i.strip() for i in str(x).split(',')])

vertical = {}
for _, row in df.iterrows():
    t_id = row['TiD']
    for item in row['items']:
        vertical.setdefault(item, set()).add(t_id)
print("\n Vertical Format:")
for item, Tids in sorted(vertical.items()):
    print(f"{item}: {sorted(list(Tids))}")

result = []
def eclat(element, items_tids, e_tids):
    for item in sorted(items_tids.keys()):
        if element and item <= element[-1]:
            continue
        tids = items_tids[item]
        sup = len(tids)
        if sup >= min_sup:
            new_element = element + [item]
            new_tids = e_tids & tids if element else tids
            itemset_str = ', '.join(sorted(new_element))
            result.append((itemset_str, sorted(list(new_tids)), sup))

            newitems = {}
            for next_item in sorted(items_tids.keys()):
                if next_item <= item:
                    continue
                common = tids & items_tids[next_item]
                if len(common) >= min_sup:
                    newitems[next_item] = common
            eclat(new_element, newitems, new_tids)

eclat([], vertical, set())
dframe = pd.DataFrame(result, columns=['Itemset', 'Transactions', 'Support'])
dframe['Size'] = dframe['Itemset'].apply(lambda x: len(x.split(', ')))
dframe.to_excel("Frequent_Itemsets.xlsx", index=False)

print("Frequent Itemsset ")
max_size = dframe['Size'].max()
for size in range(1, max_size + 1):
    level_df = dframe[dframe['Size'] == size][['Itemset', 'Support', 'Transactions']].copy()
    if not level_df.empty:
        print(f"\nL{size}({size}-Itemset)-Support >={min_sup} :")
        print("-----------" )
        for _, row in level_df.iterrows():
            print(f"{row['Itemset']}| Support:{row['Support']}|TIDs:{row['Transactions']}")
        print()

print("\n Associaton Rules")
transactions = len(df)
dframe['Itemset_List'] = dframe['Itemset'].apply(lambda x: [i.strip() for i in x.split(',')])

rules = []

for _, row in dframe.iterrows():
    items = row['Itemset_List']
    sup_both = row['Support']

    if len(items) < 2:
        continue

    for r in range(1, len(items)):
        for left in combinations(items, r):
            right = tuple(sorted(set(items) - set(left)))

            left_sup = dframe[dframe['Itemset_List'].apply(lambda x: set(left).issubset(x))]['Support'].max()
            right_sup = dframe[dframe['Itemset_List'].apply(lambda x: set(right).issubset(x))]['Support'].max()

            conf = sup_both / left_sup if left_sup > 0 else 0
            lift = (conf / (right_sup / transactions)) if right_sup > 0 else 0
            status = "Strong Rule" if conf >= min_conf else "Not Strong Rule"

            rules.append({
                'left': left,
                'right': right,
                'conf': round(conf, 3),
                'lift': round(lift, 3),
                'status': status,
                'size': r
            })

if rules:
    max_r = max(rule['size'] for rule in rules)
    for r in range(1, max_r + 1):
        print(f"\n (Rules with left = {r}):")
        print("-----------")
        for rule in rules:
            if rule['size'] == r:
                print(
                    f"{rule['left']} -> {rule['right']} | conf: {rule['conf']} | Lift: {rule['lift']} | {rule['status']}")
else:
    print("No association rules found above minimum confidence.")

strong_num = sum(1 for rule in rules if rule['status'] == "Strong Rule")
notstrong_num = sum(1 for rule in rules if rule['status'] == "Not Strong Rule")

print("---------")
print(f"Total Strong Rules: {strong_num}")
print(f"Total Not Strong Rules: {notstrong_num}")
print("---------")