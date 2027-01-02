
void FUN_0e08a578(uint param_1,int param_2)

{
  int iVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined8 uVar4;
  
  if ((*DAT_0e08a6f8 == 0) || (*(byte *)(*DAT_0e08a6f8 + 6) != param_1)) {
    if ((*DAT_0e08a700 == 0) || (*(byte *)(*DAT_0e08a700 + 6) != param_1)) {
      if (*(byte *)(*DAT_0e08a708 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a70c + -0x140;
        iVar2 = DAT_0e08a70c;
      }
      else if (*(byte *)(*DAT_0e08a710 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a714 + -0x170;
        iVar2 = DAT_0e08a714;
      }
      else if (*(byte *)(*DAT_0e08a718 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a71c + -0x200;
        iVar2 = DAT_0e08a71c;
      }
      else if (*(byte *)(*DAT_0e08a720 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a724 + -0x230;
        iVar2 = DAT_0e08a724;
      }
      else if (*(byte *)(*DAT_0e08a728 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a72c + -0x260;
        iVar2 = DAT_0e08a72c;
      }
      else {
        if (*(byte *)(*DAT_0e08a730 + 6) != param_1) {
          return;
        }
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_0e08a734 + -0x290;
        iVar2 = DAT_0e08a734;
      }
      (*DAT_0e08f26c)(iVar1,iVar2,(int)uVar4,(int)((ulonglong)uVar4 >> 0x20));
      return;
    }
    puVar3 = DAT_0e08a704;
  }
  else {
    puVar3 = DAT_0e08a6fc;
  }
  if ((code *)*puVar3 == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e08a598. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)*puVar3)();
  return;
}

