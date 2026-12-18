import copy
import pickle
from dataclasses import asdict, dataclass

import pytest

from asn1python import Asn1Boolean


class MyBool(Asn1Boolean):
    """Shape of a generated alias such as `MY-BOOL ::= BOOLEAN` (a subclass without __slots__)."""


@dataclass
class Holder:
    flag: MyBool


@pytest.mark.parametrize("cls", [Asn1Boolean, MyBool])
@pytest.mark.parametrize("val", [True, False])
def test_copy_and_pickle_round_trip(cls, val):
    b = cls(val)
    for clone in (copy.copy(b), copy.deepcopy(b), pickle.loads(pickle.dumps(b))):
        assert type(clone) is cls
        assert clone == val
        assert bool(clone) is val


def test_asdict_of_dataclass_holding_wrapped_boolean():
    # esa/asn1scc#440: asdict() deep-copies the field and used to recurse forever in __getattr__
    d = asdict(Holder(flag=MyBool(True)))
    assert d == {"flag": True}
    assert type(d["flag"]) is MyBool


def test_attribute_delegation_to_bool_still_works():
    assert Asn1Boolean(True).real == 1
    assert Asn1Boolean(True).bit_length() == 1


def test_missing_attribute_raises_attribute_error():
    with pytest.raises(AttributeError):
        Asn1Boolean(True).no_such_attribute
    # an instance whose _val was never set (as copy/pickle create it) must not recurse
    bare = Asn1Boolean.__new__(Asn1Boolean)
    with pytest.raises(AttributeError):
        bare.no_such_attribute
