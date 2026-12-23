from math import sqrt, erfc

def compare(label,a,b,n):
    assert 0<a<n and 0<b<n
    p,q = a/n,b/n
    half = 1.96*sqrt((p*(1-p)+q*(1-q))/n)
    pooled = (p+q)/2
    pv = erfc(abs(q-p)/sqrt(4*pooled*(1-pooled)/n))
    print(f'{label}: {q-p:+.2%} (95% CI {q-p-half:+.2%} to {q-p+half:+.2%}), p={pv:.4f}')
    return q-p-half,q-p+half

# Fixed, synthetic counts of unique users in a balanced experiment
lift = compare('Conversion',2000,2200,20000)
harm = compare('Support contacts',500,590,20000)
print('Launch' if lift[0]>0 and harm[1]<.005 else 'Hold')
