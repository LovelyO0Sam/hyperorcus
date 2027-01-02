
void FUN_0e08438c(int param_1,code *UNRECOVERED_JUMPTABLE)

{
  uint *puVar1;
  
  puVar1 = (uint *)(param_1 + (uint)*(byte *)(param_1 + 0x20) * -0x24 + -0x1c);
  *puVar1 = *puVar1 & ~(1 << (uint)*(byte *)(param_1 + 0x20));
  FUN_0e08436e();
                    /* WARNING: Could not recover jumptable at 0x0e0843c6. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)(param_1,0);
  return;
}

