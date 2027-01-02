
void FUN_23001c60(uint param_1,int param_2)

{
  int iVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined8 uVar4;
  
  if ((*DAT_23001de0 == 0) || (*(byte *)(*DAT_23001de0 + 6) != param_1)) {
    if ((*DAT_23001de8 == 0) || (*(byte *)(*DAT_23001de8 + 6) != param_1)) {
      if (*(byte *)(*DAT_23001df0 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_23001df4 + -0x140;
        iVar2 = DAT_23001df4;
      }
      else if (*(byte *)(*DAT_23001df8 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_23001dfc + -0x170;
        iVar2 = DAT_23001dfc;
      }
      else if (*(byte *)(*DAT_23001e00 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_23001e04 + -0x200;
        iVar2 = DAT_23001e04;
      }
      else if (*(byte *)(*DAT_23001e08 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_23001e0c + -0x230;
        iVar2 = DAT_23001e0c;
      }
      else if (*(byte *)(*DAT_23001e10 + 6) == param_1) {
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_23001e14 + -0x260;
        iVar2 = DAT_23001e14;
      }
      else {
        if (*(byte *)(*DAT_23001e18 + 6) != param_1) {
          return;
        }
        if (param_2 == 0) {
          uVar4 = 0;
        }
        else {
          uVar4 = thunk_FUN_0e0682a8(param_2 * 0x7a12 + 999,0,1000,0);
        }
        iVar1 = DAT_23001e1c + -0x290;
        iVar2 = DAT_23001e1c;
      }
      (*DAT_23006954)(iVar1,iVar2,(int)uVar4,(int)((ulonglong)uVar4 >> 0x20));
      return;
    }
    puVar3 = DAT_23001dec;
  }
  else {
    puVar3 = DAT_23001de4;
  }
  if ((code *)*puVar3 == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x23001c80. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*(code *)*puVar3)();
  return;
}

