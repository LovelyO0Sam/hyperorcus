
void FUN_0e082582(int param_1)

{
  int iVar1;
  int iVar2;
  uint *puVar3;
  code *UNRECOVERED_JUMPTABLE;
  
  iVar1 = *(int *)(param_1 + 0x10);
  iVar2 = *(int *)(iVar1 + 0x10);
  puVar3 = (uint *)(iVar2 + 0x10);
  *puVar3 = *puVar3 & 0xfffffffe;
  UNRECOVERED_JUMPTABLE = (code *)**(undefined4 **)(iVar2 + 4);
  if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e0825a0. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)(iVar1,0);
  return;
}

