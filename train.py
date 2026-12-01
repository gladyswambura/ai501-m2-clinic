from clinic.data import make_appointments
from clinic.evaluate import summary
from clinic.model import predict, save, train

old = make_appointments(4000, seed=1)   # used for learning
new = make_appointments(2000, seed=2)   # never seen during learning

weights = train(old)
save(weights)
average = sum(r["missed"] for r in old) / len(old)

print("weights:", [round(w, 2) for w in weights])
for name, predictions in (("baseline (same guess for everyone)", [average] * len(new)),
                          ("logistic regression", [predict(weights, r) for r in new])):
    print("\n" + name)
    for group, values in summary(new, predictions).items():
        print(f"  {group:5} n={values['count']:4} actual={values['actual_rate']:.3f} "
              f"predicted={values['predicted_rate']:.3f} brier={values['brier']:.4f}")