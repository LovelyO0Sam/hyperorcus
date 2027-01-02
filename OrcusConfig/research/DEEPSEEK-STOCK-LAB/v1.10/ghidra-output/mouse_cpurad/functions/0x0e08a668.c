
void FUN_0e08a668(uint param_1,int param_2)

{
  int iVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined8 uVar4;
  
  if ((*DAT_0e08a7e8 == 0) || (*(byte *)(*DAT_0e08a7e8 + 6) != param_1)) {
    if ((*DAT_0e08a7f0 == 0) || (*(byte *)(*DAT_0e08a7f0 + 6) != param_1)) {
      if (*(byte *)(*DAT_0e08a7f8 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a7fc + -0x140;
        iVar2 = DAT_0e08a7fc;
      }
      else if (*(byte *)(*DAT_0e08a800 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a804 + -0x170;
        iVar2 = DAT_0e08a804;
      }
      else if (*(byte *)(*DAT_0e08a808 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a80c + -0x200;
        iVar2 = DAT_0e08a80c;
      }
      else if (*(byte *)(*DAT_0e08a810 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a814 + -0x230;
        iVar2 = DAT_0e08a814;
      }
      else if (*(byte *)(*DAT_0e08a818 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a81c + -0x260;
        iVar2 = DAT_0e08a81c;
      }
      else {
        if (*(byte *)(*DAT_0e08a820 + 6) != param_1) {
          return;
        }
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a824 + -0x290;
        iVar2 = DAT_0e08a824;
      }
      (*DAT_0e08f30c)(iVar1,iVar2,(int)uVar4,(int)((ulonglong)uVar4 >> 0x20));
      return;
    }
    puVar3 = DAT_0e08a7f4;
  }
  else {
    puVar3 = DAT_0e08a7ec;
  }
  if ((code *)*puVar3 == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e08a688. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)*puVar3)();
  return;
}

